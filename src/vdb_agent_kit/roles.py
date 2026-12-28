"""Role definitions for MCP database accounts.

Each role lists the privileges granted on the application schema and, optionally,
global privileges. Keep these minimal: an AI agent should only get what its task needs.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Role:
    name: str
    summary: str
    schema_privileges: frozenset[str]
    global_privileges: frozenset[str] = frozenset()
    default_max_statement_time: int = 0
    default_max_connections: int = 5


READONLY = Role(
    name="readonly",
    summary="Read data and schema; no writes, no DDL.",
    schema_privileges=frozenset({"SELECT", "SHOW VIEW"}),
    default_max_statement_time=30,
)

EXPLAIN = Role(
    name="explain",
    summary="Read-only plus PROCESS, so the agent can inspect running queries "
    "(SHOW PROCESSLIST, SHOW EXPLAIN FOR <id>) while tuning.",
    schema_privileges=frozenset({"SELECT", "SHOW VIEW"}),
    global_privileges=frozenset({"PROCESS"}),
    default_max_statement_time=60,
)

MIGRATOR = Role(
    name="migrator",
    summary="Apply schema migrations and data fixes inside one schema only.",
    schema_privileges=frozenset(
        {
            "SELECT",
            "INSERT",
            "UPDATE",
            "DELETE",
            "CREATE",
            "ALTER",
            "DROP",
            "INDEX",
            "REFERENCES",
            "CREATE VIEW",
            "SHOW VIEW",
            "CREATE ROUTINE",
            "ALTER ROUTINE",
            "EXECUTE",
            "TRIGGER",
            "EVENT",
            "LOCK TABLES",
            "CREATE TEMPORARY TABLES",
        }
    ),
    default_max_connections=2,
)

ROLES: dict[str, Role] = {r.name: r for r in (READONLY, EXPLAIN, MIGRATOR)}

# Privilege order used when rendering GRANT statements (stable, readable output).
PRIVILEGE_ORDER: tuple[str, ...] = (
    "SELECT",
    "INSERT",
    "UPDATE",
    "DELETE",
    "CREATE",
    "ALTER",
    "DROP",
    "INDEX",
    "REFERENCES",
    "CREATE VIEW",
    "SHOW VIEW",
    "CREATE ROUTINE",
    "ALTER ROUTINE",
    "EXECUTE",
    "TRIGGER",
    "EVENT",
    "LOCK TABLES",
    "CREATE TEMPORARY TABLES",
    "PROCESS",
)


def ordered(privileges: frozenset[str]) -> list[str]:
    """Return privileges in canonical order."""
    return sorted(privileges, key=PRIVILEGE_ORDER.index)
