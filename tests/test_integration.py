"""Integration tests against a real MariaDB with TLS (see scripts/start-mariadb-tls.sh).

Required env: VDB_ADMIN_HOST, VDB_ADMIN_PORT, VDB_ADMIN_USER, VDB_ADMIN_PASSWORD,
VDB_ADMIN_SSL_CA.
"""

from __future__ import annotations

import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any

import pymysql
import pytest

from vdb_agent_kit import db
from vdb_agent_kit.cli import main

pytestmark = pytest.mark.integration
SQL_DIR = Path(__file__).resolve().parents[1] / "sql"
PASSWORD = "Agent-test-pw-1"
DENIED = {1044, 1045, 1142, 1227}


@pytest.fixture(scope="module")
def admin() -> Iterator[Any]:
    conn = db.connect(db.ConnInfo.from_env())
    with conn.cursor() as cur:
        cur.execute("CREATE DATABASE IF NOT EXISTS app")
        cur.execute("CREATE TABLE IF NOT EXISTS app.items (id INT PRIMARY KEY, name TEXT)")
        cur.execute("INSERT IGNORE INTO app.items VALUES (1, 'phở'), (2, 'bún chả')")
    yield conn
    conn.close()


def login(user: str, *, tls: bool = True) -> Any:
    info = db.ConnInfo.from_env()
    ssl: dict[str, Any] | None = {"ca": info.ssl_ca} if tls else None
    return pymysql.connect(
        host=info.host,
        port=info.port,
        user=user,
        password=PASSWORD,
        database="app",
        ssl=ssl,
        ssl_disabled=not tls,
        autocommit=True,
    )


def apply(role: str, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("VDB_AGENT_PASSWORD", PASSWORD)
    assert main(["grants", "--role", role, "--db", "app", "--revoke", "--apply"]) == 0
    assert main(["grants", "--role", role, "--db", "app", "--apply"]) == 0
    assert main(["validate", "--role", role, "--db", "app"]) == 0


def expect_denied(conn: Any, sql: str) -> None:
    with pytest.raises(pymysql.err.MySQLError) as exc, conn.cursor() as cur:
        cur.execute(sql)
    assert exc.value.args[0] in DENIED, exc.value


def test_readonly(admin: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    apply("readonly", monkeypatch)
    with admin.cursor() as cur:
        cur.execute("SHOW GRANTS FOR 'mcp_ro_app'@'%'")
        grants = " ".join(r[0] for r in cur.fetchall())
    assert "SELECT, SHOW VIEW ON `app`.*" in grants
    conn = login("mcp_ro_app")
    with conn.cursor() as cur:
        cur.execute("SELECT COUNT(*) FROM items")
        assert cur.fetchone()[0] == 2
        cur.execute("SHOW STATUS LIKE 'Ssl_cipher'")
        assert cur.fetchone()[1]
    expect_denied(conn, "INSERT INTO items VALUES (3, 'x')")
    expect_denied(conn, "DELETE FROM items")
    expect_denied(conn, "CREATE TABLE t (id INT)")
    expect_denied(conn, "SELECT * FROM mysql.user")
    conn.close()


def test_readonly_requires_tls(admin: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    apply("readonly", monkeypatch)
    with pytest.raises(pymysql.err.OperationalError) as exc:
        login("mcp_ro_app", tls=False)
    assert exc.value.args[0] == 1045


def test_explain(admin: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    apply("explain", monkeypatch)
    conn = login("mcp_ex_app")
    with conn.cursor() as cur:
        cur.execute("EXPLAIN SELECT * FROM items WHERE id = 1")
        assert cur.fetchall()
        cur.execute("SHOW PROCESSLIST")
        assert cur.fetchall()
    expect_denied(conn, "UPDATE items SET name = 'x'")
    conn.close()


def test_migrator(admin: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    apply("migrator", monkeypatch)
    conn = login("mcp_mig_app")
    with conn.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS mig_t (id INT PRIMARY KEY)")
        cur.execute("ALTER TABLE mig_t ADD COLUMN IF NOT EXISTS v INT")
        cur.execute("INSERT INTO mig_t VALUES (1, 1) ON DUPLICATE KEY UPDATE v = 1")
        cur.execute("DROP TABLE mig_t")
    expect_denied(conn, "CREATE DATABASE other")
    expect_denied(conn, "SELECT * FROM mysql.user")
    conn.close()


def test_validate_detects_drift(admin: Any, monkeypatch: pytest.MonkeyPatch) -> None:
    apply("readonly", monkeypatch)
    with admin.cursor() as cur:
        cur.execute("GRANT INSERT ON app.* TO 'mcp_ro_app'@'%'")
    assert main(["validate", "--role", "readonly", "--db", "app"]) == 1


@pytest.mark.parametrize("role", ["readonly", "explain", "migrator"])
def test_sql_templates_apply(admin: Any, role: str) -> None:
    script = (SQL_DIR / f"{role}.sql").read_text()
    script = script.replace("<strong-password-from-secret-manager>", PASSWORD)
    db.run_script(admin, script)
    user = {"readonly": "mcp_ro_app", "explain": "mcp_ex_app", "migrator": "mcp_mig_app"}[role]
    login(user).close()
    assert os.environ["VDB_ADMIN_HOST"]
