-- Migration MCP account for schema `app` only. Use it for reviewed migrations, ideally
-- against a staging copy first. No global privileges.
CREATE USER IF NOT EXISTS 'mcp_mig_app'@'%' IDENTIFIED BY '<strong-password-from-secret-manager>';
ALTER USER 'mcp_mig_app'@'%' REQUIRE SSL WITH MAX_USER_CONNECTIONS 2;
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES, CREATE VIEW, SHOW VIEW, CREATE ROUTINE, ALTER ROUTINE, EXECUTE, TRIGGER, EVENT, LOCK TABLES, CREATE TEMPORARY TABLES ON `app`.* TO 'mcp_mig_app'@'%';
