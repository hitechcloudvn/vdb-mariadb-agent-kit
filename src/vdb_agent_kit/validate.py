"""Validate that an existing account matches its least-privilege role."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass, field

from .sql import AccountSpec

_GRANT = re.compile(r"^GRANT (?P<privs>.+?) ON (?P<target>\S+) TO ", re.IGNORECASE)
_MAX_CONN = re.compile(r"MAX_USER_CONNECTIONS (\d+)", re.IGNORECASE)
_MAX_STMT = re.compile(r"MAX_STATEMENT_TIME ([\d.]+)", re.IGNORECASE)


@dataclass
class Report:
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        return not self.problems


def parse_grants(lines: Iterable[str]) -> dict[str, set[str]]:
    """Map grant target (``*.*``, ``app.*``) to the set of privileges.

    Backticks are stripped from targets. ``USAGE`` is ignored.
    """
    result: dict[str, set[str]] = {}
    for line in lines:
        m = _GRANT.match(line.strip())
        if not m:
            continue
        target = m.group("target").replace("`", "")
        privs = {p.strip().upper() for p in m.group("privs").split(",")}
        privs.discard("USAGE")
        if privs:
            result.setdefault(target, set()).update(privs)
        if re.search(r"WITH GRANT OPTION", line, re.IGNORECASE):
            result.setdefault(target, set()).add("GRANT OPTION")
    return result


def check(spec: AccountSpec, grants: Iterable[str], create_user: str) -> Report:
    """Compare SHOW GRANTS + SHOW CREATE USER output with the expected spec."""
    report = Report()
    actual = parse_grants(grants)
    expected: dict[str, set[str]] = {f"{spec.database}.*": set(spec.role.schema_privileges)}
    if spec.global_privileges:
        expected["*.*"] = set(spec.global_privileges)

    for target in sorted(set(actual) | set(expected)):
        have, want = actual.get(target, set()), expected.get(target, set())
        if extra := have - want:
            report.problems.append(f"{target}: unexpected privileges {sorted(extra)}")
        if missing := want - have:
            report.problems.append(f"{target}: missing privileges {sorted(missing)}")

    if spec.require_ssl and not re.search(r"REQUIRE (SSL|X509|ISSUER|SUBJECT)", create_user, re.I):
        report.problems.append("account does not REQUIRE SSL")
    m = _MAX_CONN.search(create_user)
    if not m or int(m.group(1)) == 0:
        report.problems.append("MAX_USER_CONNECTIONS is not set")
    elif int(m.group(1)) > spec.max_connections:
        report.problems.append(
            f"MAX_USER_CONNECTIONS is {m.group(1)}, expected <= {spec.max_connections}"
        )
    if spec.max_statement_time:
        s = _MAX_STMT.search(create_user)
        if not s or float(s.group(1)) == 0:
            report.problems.append("MAX_STATEMENT_TIME is not set")
    return report
