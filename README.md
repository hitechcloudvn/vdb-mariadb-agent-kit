<p align="center"><img src="docs/presentation/images/banner-en.png" alt="Agent accounts and skills for vDB MariaDB: Least-privilege database accounts and skills for AI coding agents that work with vDB MariaDB"></p>

# Agent accounts and skills for vDB MariaDB

**English** · [Tiếng Việt](README.vi.md)

A command line tool and four agent skills for teams that connect Claude Code, Codex, Cursor or VS Code Copilot to HiTechCloud vDB MariaDB. `vdb-agent-kit` creates one restricted account per agent and later checks that its privileges have not changed. It works next to the official [MariaDB AI Plugins](https://github.com/mariadb/ai-plugins) and does not fork or copy them. Python 3.10 or later.

> Independent project by HiTechCloud. Not an official product of, and not endorsed by, the MariaDB Foundation or MariaDB plc. MariaDB is a trademark of MariaDB plc / MariaDB Foundation.

**Showcase**: [features, flow, components](docs/presentation/SHOWCASE.md) · **Overview deck**: [PowerPoint](docs/presentation/vdb-mariadb-agent-kit-en.pptx), [PDF](docs/presentation/vdb-mariadb-agent-kit-en.pdf)

<p align="center"><img src="docs/presentation/images/features-en.png" alt="What the kit adds to the official plugins: Three roles; Drift check; Plain SQL templates; Four agent skills; Passwords stay out of arguments; Skill linter"></p>

## How it works

<p align="center"><img src="docs/presentation/images/flow-en.png" alt="Pick a role → Review the SQL → Apply over TLS → Validate → Register in mariadb-shell"></p>

## What it adds

* **`vdb-agent-kit` CLI**: generates and validates least-privilege MCP accounts
  (`readonly`, `explain`, `migrator`) with `REQUIRE SSL`, `MAX_USER_CONNECTIONS` and a
  statement time limit.
* **SQL templates** in [`sql/`](sql) for people who prefer plain SQL.
* **HiTechCloud agent skills** in [Agent Skills](https://agentskills.io) format:
  sizing, secure connection, HA/backup responsibilities, version compatibility.
* **A step-by-step guide**: [docs/agents.md](docs/agents.md).

## Quick start

```sh
pipx install git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
export VDB_AGENT_PASSWORD='<new-password-from-your-secret-manager>'
vdb-agent-kit grants --role readonly --db app
```

Output:

```sql
-- vdb-agent-kit: role=readonly db=app
CREATE USER IF NOT EXISTS 'mcp_ro_app'@'%' IDENTIFIED BY '...';
ALTER USER 'mcp_ro_app'@'%' REQUIRE SSL WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 30;
GRANT SELECT, SHOW VIEW ON `app`.* TO 'mcp_ro_app'@'%';
```

Apply and verify against your vDB service (connection details from the customer portal
https://my.hitechcloud.vn):

```sh
export VDB_ADMIN_HOST='<your-vdb-host>' VDB_ADMIN_USER='<admin-user>' VDB_ADMIN_SSL_CA=vdb-ca.pem
read -rs VDB_ADMIN_PASSWORD && export VDB_ADMIN_PASSWORD
vdb-agent-kit grants --role readonly --db app --apply
vdb-agent-kit validate --role readonly --db app      # exit 1 if privileges drifted
```

Then install the official plugin and register the connection:

```text
/plugin marketplace add mariadb/ai-plugins      # Claude Code
/plugin install dev@mariadb
```

```sh
mariadb-shell -- mcp setup --addConnection='mariadb://mcp_ro_app@<your-vdb-host>:3306' \
  --passwordEnv=VDB_AGENT_PASSWORD --nonInteractive
```

Full instructions for every agent: **[docs/agents.md](docs/agents.md)**.

## CLI reference

| Command | Purpose |
|---|---|
| `vdb-agent-kit roles` | list roles |
| `vdb-agent-kit grants --role R --db DB [--apply] [--revoke]` | print / apply / drop the account |
| `vdb-agent-kit validate --role R --db DB` | compare `SHOW GRANTS` + `SHOW CREATE USER` with the role |
| `vdb-agent-kit lint-skills [skills]` | lint `SKILL.md` frontmatter and house rules |

Options: `--user`, `--host` (default `%`), `--max-connections`, `--max-statement-time`,
`--no-global` (skip `PROCESS`), `--no-require-ssl` (local sandboxes only),
`--password-env VAR` (default `VDB_AGENT_PASSWORD`), `--generate-password`.
Passwords are never accepted as command-line arguments. Admin connection for
`--apply`/`validate`: `VDB_ADMIN_HOST`, `VDB_ADMIN_PORT`, `VDB_ADMIN_USER`,
`VDB_ADMIN_PASSWORD`, `VDB_ADMIN_SSL_CA` (TLS is always used).

## Skills

| Skill | Use |
|---|---|
| [vdb-mariadb-sizing](skills/vdb-mariadb-sizing/SKILL.md) | plan + order options from a workload brief (never prices; see the [product page](https://hitechcloud.vn/en/vdb-mariadb/)) |
| [vdb-mariadb-connect](skills/vdb-mariadb-connect/SKILL.md) | TLS, IP allow list, private VPC, read replicas, MCP connection |
| [vdb-mariadb-ha-backup](skills/vdb-mariadb-ha-backup/SKILL.md) | HA and backup retention; HiTechCloud vs customer responsibilities |
| [vdb-mariadb-version-compat](skills/vdb-mariadb-version-compat/SKILL.md) | 11.8 / 11.4 / 10.11 LTS; MariaDB Vector needs 11.8 |

vDB MariaDB offers 11.8 LTS, 11.4 LTS and 10.11 LTS; MariaDB Vector needs 11.8.
Keep a local MariaDB 11.8 container for development; moving to vDB only changes the DSN.

## Development

[![CI](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit/actions/workflows/ci.yml/badge.svg)](https://github.com/hitechcloudvn/vdb-mariadb-agent-kit/actions/workflows/ci.yml)

```sh
pip install -e '.[dev]'
ruff check . && ruff format --check . && mypy && pytest
# integration (needs Docker): TLS MariaDB on port 3311
MARIADB_ROOT_PASSWORD=dev-root-pw scripts/start-mariadb-tls.sh 11.4 3311 /tmp/vdb-certs
VDB_ADMIN_HOST=127.0.0.1 VDB_ADMIN_PORT=3311 VDB_ADMIN_USER=root \
VDB_ADMIN_PASSWORD=dev-root-pw VDB_ADMIN_SSL_CA=/tmp/vdb-certs/ca.pem pytest -m integration
```

CI runs unit tests, skill lint, and integration tests on MariaDB **10.11**, **11.4** and **11.8**
(the vDB versions): it applies each role, checks `SHOW GRANTS`, and asserts that
writes are denied for `readonly`/`explain` and that non-TLS logins are refused.

## Related

* Official MariaDB AI Plugins: https://github.com/mariadb/ai-plugins (GPL-2.0)
* vDB MariaDB: https://hitechcloud.vn/en/vdb-mariadb/
* Terraform module: https://github.com/hitechcloudvn/vdb-mariadb-terraform

## License

Apache-2.0, see [LICENSE](LICENSE).

## Project documents

[License](LICENSE) · [Notices](NOTICE) · [Security policy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md) · [Support](SUPPORT.md) · [Changelog](CHANGELOG.md)
