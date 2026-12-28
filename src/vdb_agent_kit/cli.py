"""Command-line interface: ``vdb-agent-kit``."""

from __future__ import annotations

import argparse
import os
import secrets
import sys
from pathlib import Path

from . import __version__, db, skills
from .roles import ROLES
from .sql import AccountSpec, SpecError, default_user, render, render_revoke
from .validate import check


def _spec(args: argparse.Namespace) -> AccountSpec:
    role = ROLES[args.role]
    return AccountSpec(
        role=role,
        database=args.db,
        user=args.user or default_user(role, args.db),
        host=args.host,
        max_connections=args.max_connections or role.default_max_connections,
        max_statement_time=(
            role.default_max_statement_time
            if args.max_statement_time is None
            else args.max_statement_time
        ),
        require_ssl=not args.no_require_ssl,
        include_global=not args.no_global,
    )


def _password(args: argparse.Namespace) -> str:
    value = os.environ.get(args.password_env)
    if value:
        return value
    if args.generate_password:
        generated = secrets.token_urlsafe(24)
        print(
            f"-- generated password (store it in your secret manager): {generated}", file=sys.stderr
        )
        return generated
    raise SystemExit(
        f"set {args.password_env} or pass --generate-password "
        "(the password is never taken from the command line)"
    )


def cmd_grants(args: argparse.Namespace) -> int:
    spec = _spec(args)
    sql = render_revoke(spec) if args.revoke else render(spec, _password(args))
    if args.apply:
        conn = db.connect(db.ConnInfo.from_env())
        try:
            db.run_script(conn, sql)
        finally:
            conn.close()
        print(f"applied {spec.role.name} grants for {spec.account}", file=sys.stderr)
    else:
        sys.stdout.write(sql)
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    spec = _spec(args)
    conn = db.connect(db.ConnInfo.from_env())
    try:
        grants, create_user = db.fetch_account(conn, spec.user, spec.host)
    finally:
        conn.close()
    report = check(spec, grants, create_user)
    for problem in report.problems:
        print(f"FAIL {problem}")
    if report.ok:
        print(f"OK {spec.account} matches role {spec.role.name}")
    return 0 if report.ok else 1


def cmd_lint_skills(args: argparse.Namespace) -> int:
    results = skills.lint_tree(Path(args.path))
    failed = False
    for path, problems in results.items():
        for problem in problems:
            failed = True
            print(f"{path}: {problem}")
    if not failed:
        print(f"{len(results)} skills OK")
    return 1 if failed else 0


def cmd_roles(_: argparse.Namespace) -> int:
    for role in ROLES.values():
        print(f"{role.name:9} {role.summary}")
    return 0


def _add_account_args(p: argparse.ArgumentParser) -> None:
    p.add_argument("--role", required=True, choices=sorted(ROLES))
    p.add_argument("--db", required=True, help="application schema the account may use")
    p.add_argument("--user", help="account name (default: mcp_<role>_<db>)")
    p.add_argument("--host", default="%", help="account host pattern (default: %%)")
    p.add_argument("--max-connections", type=int, help="MAX_USER_CONNECTIONS")
    p.add_argument("--max-statement-time", type=int, help="seconds; 0 disables")
    p.add_argument(
        "--no-require-ssl", action="store_true", help="omit REQUIRE SSL (local sandboxes only)"
    )
    p.add_argument(
        "--no-global",
        action="store_true",
        help="skip global privileges (e.g. PROCESS) if you cannot grant them",
    )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="vdb-agent-kit", description=__doc__)
    parser.add_argument("--version", action="version", version=__version__)
    sub = parser.add_subparsers(dest="command", required=True)

    g = sub.add_parser("grants", help="print (or apply) SQL for an MCP account")
    _add_account_args(g)
    g.add_argument(
        "--password-env",
        default="VDB_AGENT_PASSWORD",
        help="environment variable holding the account password",
    )
    g.add_argument("--generate-password", action="store_true")
    g.add_argument("--revoke", action="store_true", help="print DROP USER instead")
    g.add_argument(
        "--apply",
        action="store_true",
        help="execute with the admin connection from VDB_ADMIN_* env vars",
    )
    g.set_defaults(func=cmd_grants)

    v = sub.add_parser("validate", help="check an existing account against its role")
    _add_account_args(v)
    v.set_defaults(func=cmd_validate)

    s = sub.add_parser("lint-skills", help="lint skills/<name>/SKILL.md files")
    s.add_argument("path", nargs="?", default="skills")
    s.set_defaults(func=cmd_lint_skills)

    r = sub.add_parser("roles", help="list roles")
    r.set_defaults(func=cmd_roles)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        return int(args.func(args))
    except SpecError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
