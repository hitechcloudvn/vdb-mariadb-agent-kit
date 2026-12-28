"""Thin database access layer (PyMySQL) used by ``apply`` and ``validate``."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

import pymysql


@dataclass(frozen=True)
class ConnInfo:
    host: str
    port: int
    user: str
    password: str
    ssl_ca: str | None

    @classmethod
    def from_env(cls, prefix: str = "VDB_ADMIN_") -> ConnInfo:
        """Read ``<prefix>HOST/PORT/USER/PASSWORD/SSL_CA`` from the environment."""
        try:
            host = os.environ[f"{prefix}HOST"]
            user = os.environ[f"{prefix}USER"]
            password = os.environ[f"{prefix}PASSWORD"]
        except KeyError as exc:
            raise SystemExit(f"missing environment variable {exc.args[0]}") from exc
        return cls(
            host=host,
            port=int(os.environ.get(f"{prefix}PORT", "3306")),
            user=user,
            password=password,
            ssl_ca=os.environ.get(f"{prefix}SSL_CA") or None,
        )


def connect(info: ConnInfo) -> Any:
    """Open a TLS connection; the server certificate is verified when a CA is given."""
    ssl: dict[str, Any] = {"ca": info.ssl_ca} if info.ssl_ca else {"check_hostname": False}
    return pymysql.connect(
        host=info.host,
        port=info.port,
        user=info.user,
        password=info.password,
        ssl=ssl,
        connect_timeout=10,
        autocommit=True,
    )


def run_script(conn: Any, script: str) -> None:
    """Execute a script of ``;``-terminated statements (comments skipped)."""
    with conn.cursor() as cur:
        for stmt in split_statements(script):
            cur.execute(stmt)


def split_statements(script: str) -> list[str]:
    """Split on line-ending semicolons; our generated SQL has one statement per line."""
    body = [ln for ln in script.splitlines() if ln.strip() and not ln.lstrip().startswith("--")]
    return [ln.rstrip().rstrip(";") for ln in body]


def fetch_account(conn: Any, user: str, host: str) -> tuple[list[str], str]:
    """Return (SHOW GRANTS lines, SHOW CREATE USER text) for an account."""
    with conn.cursor() as cur:
        cur.execute("SHOW GRANTS FOR %s@%s", (user, host))
        grants = [row[0] for row in cur.fetchall()]
        cur.execute("SHOW CREATE USER %s@%s", (user, host))
        create = str(cur.fetchone()[0])
    return grants, create
