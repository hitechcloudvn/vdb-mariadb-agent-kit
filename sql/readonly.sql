-- Read-only MCP account for schema `app`. Replace the password placeholder before use.
CREATE USER IF NOT EXISTS 'mcp_ro_app'@'%' IDENTIFIED BY '<strong-password-from-secret-manager>';
ALTER USER 'mcp_ro_app'@'%' REQUIRE SSL WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 30;
GRANT SELECT, SHOW VIEW ON `app`.* TO 'mcp_ro_app'@'%';
