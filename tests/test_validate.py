from vdb_agent_kit.roles import ROLES
from vdb_agent_kit.sql import AccountSpec
from vdb_agent_kit.validate import check, parse_grants

RO = AccountSpec(role=ROLES["readonly"], database="app", user="mcp_ro_app", max_statement_time=30)
CREATE_OK = (
    "CREATE USER `mcp_ro_app`@`%` IDENTIFIED BY PASSWORD '*X' REQUIRE SSL "
    "WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 30.000000"
)
GRANTS_OK = [
    "GRANT USAGE ON *.* TO `mcp_ro_app`@`%` IDENTIFIED BY PASSWORD '*X' REQUIRE SSL",
    "GRANT SELECT, SHOW VIEW ON `app`.* TO `mcp_ro_app`@`%`",
]


def test_parse_grants() -> None:
    assert parse_grants(GRANTS_OK) == {"app.*": {"SELECT", "SHOW VIEW"}}


def test_ok() -> None:
    assert check(RO, GRANTS_OK, CREATE_OK).ok


def test_extra_privilege_and_grant_option() -> None:
    grants = [*GRANTS_OK, "GRANT INSERT ON `app`.* TO `mcp_ro_app`@`%` WITH GRANT OPTION"]
    problems = check(RO, grants, CREATE_OK).problems
    assert any("unexpected" in p and "INSERT" in p and "GRANT OPTION" in p for p in problems)


def test_missing_ssl_and_limits() -> None:
    problems = check(RO, GRANTS_OK, "CREATE USER `mcp_ro_app`@`%`").problems
    assert "account does not REQUIRE SSL" in problems
    assert "MAX_USER_CONNECTIONS is not set" in problems
    assert "MAX_STATEMENT_TIME is not set" in problems


def test_too_many_connections() -> None:
    create = CREATE_OK.replace("MAX_USER_CONNECTIONS 5", "MAX_USER_CONNECTIONS 50")
    assert any("expected <= 5" in p for p in check(RO, GRANTS_OK, create).problems)


def test_missing_privilege() -> None:
    grants = ["GRANT SELECT ON `app`.* TO `mcp_ro_app`@`%`"]
    assert any("missing" in p for p in check(RO, grants, CREATE_OK).problems)
