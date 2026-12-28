# Step by step: AI coding agents + vDB MariaDB

> **English** | [Tiếng Việt](agents.vi.md)

This guide uses the **official MariaDB AI Plugins** (https://github.com/mariadb/ai-plugins,
site https://ai-plugins.mariadb.org). Nothing here forks or repackages them: you install
them from MariaDB's own marketplace and add this kit's account tooling and HiTechCloud skills
next to them. Commands below are taken from the upstream README at the time of writing —
if they differ, upstream wins.

(`github.com/MariaDB/mcp`, the older Python MCP server, is deprecated since 3 Nov 2026 —
do not use it for new setups.)

## 0. Prerequisites

* A vDB MariaDB service ordered in the customer portal https://my.hitechcloud.vn
  (product page: https://hitechcloud.vn/en/vdb-mariadb/).
* From the portal: host (`<your-vdb-host>`), port, admin user, CA certificate
  (save it as `vdb-ca.pem`).
* Your workstation's public IP added to the service's **IP allow list** (or use the
  private VPC connection from a HiTechCloud server).

## 1. Create a least-privilege account for the agent

Give every MCP connection its own account with only the privileges its task needs.

```sh
pipx install git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit   # or: pip install <wheel from Releases>

export VDB_ADMIN_HOST='<your-vdb-host>' VDB_ADMIN_PORT=3306
export VDB_ADMIN_USER='<admin-user>' VDB_ADMIN_SSL_CA="$PWD/vdb-ca.pem"
read -rs VDB_ADMIN_PASSWORD && export VDB_ADMIN_PASSWORD
read -rs VDB_AGENT_PASSWORD && export VDB_AGENT_PASSWORD   # new password for the agent account

vdb-agent-kit grants --role readonly --db app            # review the SQL
vdb-agent-kit grants --role readonly --db app --apply    # create it
vdb-agent-kit validate --role readonly --db app          # verify: OK / FAIL lines
```

| Role | Gets | Use for |
|---|---|---|
| `readonly` | `SELECT`, `SHOW VIEW` on one schema, 30 s statement limit | exploring schema and data, answering questions |
| `explain` | readonly + global `PROCESS`, 60 s limit | query tuning, `SHOW EXPLAIN FOR <id>` |
| `migrator` | DDL + DML inside one schema, 2 connections | applying reviewed migrations (prefer a staging copy) |

All accounts get `REQUIRE SSL` and `MAX_USER_CONNECTIONS`. If your admin account cannot
grant `PROCESS`, add `--no-global`. Plain SQL versions live in [`sql/`](../sql).

## 2. Install the official plugin in your agent

### Claude Code

```text
/plugin marketplace add mariadb/ai-plugins
/plugin install dev@mariadb
```

### Codex

```sh
codex plugin marketplace add mariadb/ai-plugins
codex plugin add dev@mariadb
```

### Cursor

**Customize → + Add Marketplace**, paste `https://github.com/mariadb/ai-plugins`, then
**Add** the `dev` plugin.

### VS Code (GitHub Copilot)

```sh
code --install-extension MariaDB.mariadb-shell
```

The extension offers the `mariadb-shell` MCP server as **MariaDB** in VS Code's MCP
server list. Its **Connections** view can replace step 3: add the vDB connection there
and tick **Allow MCP access to this connection**.

The first time an agent starts the MCP server, the plugin downloads `mariadb-shell`
(it lands in `~/.local/bin/mariadb-shell` if none is on your `PATH`).

## 3. Allow the vDB connection (once per machine)

The MCP server starts allowed to reach nothing. Add the vDB connection with the
agent account — the password is read from an environment variable and stored in the
shell's secret store, never on the command line:

```sh
mariadb-shell -- mcp setup \
  --addConnection='mariadb://mcp_ro_app@<your-vdb-host>:3306' \
  --passwordEnv=VDB_AGENT_PASSWORD --nonInteractive
mariadb-shell -- mcp setup --show
```

A `mariadb://` URI requires TLS and verifies the server certificate. Make sure the CA
from the portal is trusted (system trust store, or the connection's CA option described
in the mariadb-shell documentation). Interactive alternative: `mariadb-shell -- mcp setup`.

## 4. Add the HiTechCloud skills

The skills in [`skills/`](../skills) use the Agent Skills format
(`skills/<name>/SKILL.md`). Copy them next to the official ones:

```sh
git clone https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
# Claude Code (personal skills)
mkdir -p ~/.claude/skills && cp -r vdb-mariadb-agent-kit/skills/* ~/.claude/skills/
# Codex
mkdir -p ~/.codex/skills && cp -r vdb-mariadb-agent-kit/skills/* ~/.codex/skills/
# Project-local (any agent that reads .agents/skills or .claude/skills)
mkdir -p .claude/skills && cp -r vdb-mariadb-agent-kit/skills/* .claude/skills/
```

| Skill | What it does |
|---|---|
| `vdb-mariadb-sizing` | picks plan + order options from a workload brief (no prices) |
| `vdb-mariadb-connect` | TLS, IP allow list, VPC, read replicas, MCP connection |
| `vdb-mariadb-ha-backup` | HA and backup options; what HiTechCloud vs the customer manages |
| `vdb-mariadb-version-compat` | 10.11 vs 11.4; MariaDB Vector needs 11.8 (not on vDB today) |

## 5. Try it

> *Which tables in `app` have no primary key?*
> *Explain why this query is slow and suggest an index.*
> *Size a vDB MariaDB plan for 40 GB of data, 300 QPS, 90 % reads.*

## Security notes

* One account per agent and per task; rotate passwords; `DROP USER` when done
  (`vdb-agent-kit grants --role readonly --db app --revoke`).
* Use `readonly` for exploration. Use `migrator` only on a staging copy or with review.
* The official plugin's guard keeps the agent on the MCP tools instead of running
  `mariadb` with a password on the command line — keep it enabled.
