<p align="center"><img src="images/banner-en.png" alt="Agent accounts and skills for vDB MariaDB"></p>

# Agent accounts and skills for vDB MariaDB: showcase

**English** · [Tiếng Việt](SHOWCASE.vi.md) · [Back to README](../../README.md)

Least-privilege database accounts and skills for AI coding agents that work with vDB MariaDB.

Download: [PowerPoint](vdb-mariadb-agent-kit-en.pptx) · [PDF](vdb-mariadb-agent-kit-en.pdf)

## Do not hand the admin password to an agent

| Before | With this project |
| --- | --- |
| The agent logs in with the application or admin account | Each agent gets its own account, limited to one schema |
| Nobody notices when someone adds a privilege | validate compares real grants with the role and exits 1 on drift |
| A heavy query from the agent can hold the server | Connection cap on every role, statement time limit on the read roles |
| The agent guesses plan sizes and version features | Skills describe vDB sizing, TLS, HA, backup and version differences |

## What the kit adds to the official plugins

<img src="images/features-en.png" alt="Three roles; Drift check; Plain SQL templates; Four agent skills; Passwords stay out of arguments; Skill linter">

## From admin account to a safe MCP connection

<img src="images/flow-en.png" alt="Pick a role → Review the SQL → Apply over TLS → Validate → Register in mariadb-shell">

## Inside the repository

| Part | What it does |
| --- | --- |
| src/vdb_agent_kit | CLI, role definitions, SQL rendering, validation and skill linter |
| sql/ | Account templates for the three roles in plain SQL |
| skills/ | Four skills in the Agent Skills format |
| docs/agents.md | Step by step guide for Claude Code, Codex, Cursor and VS Code |
| scripts/start-mariadb-tls.sh | Local TLS server for the integration tests |

## Create the first agent account

1. Install with pipx and set VDB_AGENT_PASSWORD
2. Run grants, read the SQL, then run it again with --apply
3. Run validate, then register the account in the official plugin

```bash
pipx install \
  git+https://github.com/hitechcloudvn/vdb-mariadb-agent-kit
export VDB_AGENT_PASSWORD='<new-password>'

# print the SQL, review it
vdb-agent-kit grants --role readonly --db app
# create the account, then check it for drift
vdb-agent-kit grants --role readonly --db app --apply
vdb-agent-kit validate --role readonly --db app
```

## Limits and requirements

- **Official plugin installed separately.** The MCP server is mariadb-shell from MariaDB AI Plugins. This kit only prepares the account and skills
- **PROCESS may be refused.** If your admin account cannot grant it, the explain role needs --no-global
- **migrator can change data.** It has DDL and DML inside one schema. Try migrations on a staging copy first

## Deck preview

[<img src="images/deck-en.png" alt="Deck preview">](vdb-mariadb-agent-kit-en.pdf)
