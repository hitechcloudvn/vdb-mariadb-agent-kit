from pathlib import Path

import pytest

from vdb_agent_kit.db import split_statements
from vdb_agent_kit.roles import ROLES
from vdb_agent_kit.sql import AccountSpec, SpecError, default_user, quote_string, render

SQL_DIR = Path(__file__).resolve().parents[1] / "sql"
PLACEHOLDER = "<strong-password-from-secret-manager>"


def spec(role: str, **kw: object) -> AccountSpec:
    r = ROLES[role]
    base: dict[str, object] = {
        "role": r,
        "database": "app",
        "user": default_user(r, "app"),
        "max_connections": r.default_max_connections,
        "max_statement_time": r.default_max_statement_time,
    }
    base.update(kw)
    return AccountSpec(**base)  # type: ignore[arg-type]


def test_readonly_render() -> None:
    sql = render(spec("readonly"), "pw")
    assert "CREATE USER IF NOT EXISTS 'mcp_ro_app'@'%' IDENTIFIED BY 'pw';" in sql
    assert "REQUIRE SSL WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 30;" in sql
    assert "GRANT SELECT, SHOW VIEW ON `app`.* TO 'mcp_ro_app'@'%';" in sql
    assert "ON *.*" not in sql


def test_explain_has_process_unless_disabled() -> None:
    assert "GRANT PROCESS ON *.*" in render(spec("explain"), "pw")
    assert "GRANT PROCESS" not in render(spec("explain", include_global=False), "pw")


def test_migrator_no_global_and_no_timeout() -> None:
    sql = render(spec("migrator"), "pw")
    assert "MAX_STATEMENT_TIME" not in sql
    assert "ON *.*" not in sql
    assert "CREATE TEMPORARY TABLES ON `app`.*" in sql


def test_no_require_ssl() -> None:
    assert "REQUIRE SSL" not in render(spec("readonly", require_ssl=False), "pw")


@pytest.mark.parametrize(
    "kw",
    [
        {"database": "app`; DROP"},
        {"user": "bad'user"},
        {"host": "x' OR 1"},
        {"max_connections": 0},
        {"max_statement_time": -1},
    ],
)
def test_rejects_unsafe_values(kw: dict[str, object]) -> None:
    with pytest.raises(SpecError):
        render(spec("readonly", **kw), "pw")


def test_password_is_escaped() -> None:
    assert quote_string("a'b\\c") == "'a\\'b\\\\c'"


@pytest.mark.parametrize("role", sorted(ROLES))
def test_templates_match_generator(role: str) -> None:
    template = (SQL_DIR / f"{role}.sql").read_text()
    generated = render(spec(role), PLACEHOLDER)
    assert split_statements(template) == split_statements(generated)
