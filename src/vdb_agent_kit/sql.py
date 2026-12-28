"""Render CREATE USER / GRANT statements for an MCP account."""

from __future__ import annotations

import re
from dataclasses import dataclass

from .roles import Role, ordered

_IDENT = re.compile(r"^[A-Za-z0-9_$]{1,64}$")
_USER = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")
_HOST = re.compile(r"^[A-Za-z0-9_.%:/-]{1,255}$")


class SpecError(ValueError):
    """Raised when an account spec contains an unsafe or invalid value."""


@dataclass(frozen=True)
class AccountSpec:
    role: Role
    database: str
    user: str
    host: str = "%"
    max_connections: int = 5
    max_statement_time: int = 0
    require_ssl: bool = True
    include_global: bool = True

    def validate(self) -> None:
        if not _IDENT.match(self.database):
            raise SpecError(f"invalid database name: {self.database!r}")
        if not _USER.match(self.user):
            raise SpecError(f"invalid user name: {self.user!r}")
        if not _HOST.match(self.host):
            raise SpecError(f"invalid host pattern: {self.host!r}")
        if self.max_connections < 1:
            raise SpecError("max_connections must be >= 1")
        if self.max_statement_time < 0:
            raise SpecError("max_statement_time must be >= 0")

    @property
    def account(self) -> str:
        return f"'{self.user}'@'{self.host}'"

    @property
    def global_privileges(self) -> frozenset[str]:
        return self.role.global_privileges if self.include_global else frozenset()


def default_user(role: Role, database: str) -> str:
    """Default account name, e.g. ``mcp_ro_app``."""
    short = {"readonly": "ro", "explain": "ex", "migrator": "mig"}[role.name]
    return f"mcp_{short}_{database}"[:80]


def quote_string(value: str) -> str:
    """Quote a value as a MariaDB string literal."""
    return "'" + value.replace("\\", "\\\\").replace("'", "\\'") + "'"


def render(spec: AccountSpec, password: str) -> str:
    """Return an idempotent SQL script that creates the account and its grants."""
    spec.validate()
    limits = [f"MAX_USER_CONNECTIONS {spec.max_connections}"]
    if spec.max_statement_time:
        limits.append(f"MAX_STATEMENT_TIME {spec.max_statement_time}")
    tls = " REQUIRE SSL" if spec.require_ssl else ""
    lines = [
        f"-- vdb-agent-kit: role={spec.role.name} db={spec.database}",
        f"-- {spec.role.summary}",
        f"CREATE USER IF NOT EXISTS {spec.account} IDENTIFIED BY {quote_string(password)};",
        f"ALTER USER {spec.account}{tls} WITH {' '.join(limits)};",
        f"GRANT {', '.join(ordered(spec.role.schema_privileges))} "
        f"ON `{spec.database}`.* TO {spec.account};",
    ]
    if spec.global_privileges:
        privs = ", ".join(ordered(spec.global_privileges))
        lines.append(f"GRANT {privs} ON *.* TO {spec.account};")
    return "\n".join(lines) + "\n"


def render_revoke(spec: AccountSpec) -> str:
    """Return SQL that removes the account."""
    spec.validate()
    return f"DROP USER IF EXISTS {spec.account};\n"
