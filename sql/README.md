# SQL templates

Plain SQL versions of what `vdb-agent-kit grants` generates. Replace `app` with your
schema and set the password with a value from your secret manager. Run as the admin
account shown in the customer portal.

| File | Role |
|---|---|
| `readonly.sql` | `SELECT`, `SHOW VIEW` on one schema, 30 s statement limit |
| `explain.sql` | readonly + global `PROCESS` (inspect running queries) |
| `migrator.sql` | DDL + DML inside one schema, no global privileges |

All accounts: `REQUIRE SSL`, `MAX_USER_CONNECTIONS`. Remove with `DROP USER`.
