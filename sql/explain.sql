-- Query-tuning MCP account for schema `app`. PROCESS lets the agent run SHOW PROCESSLIST
-- and SHOW EXPLAIN FOR <thread>; drop that line if your admin account cannot grant it.
CREATE USER IF NOT EXISTS 'mcp_ex_app'@'%' IDENTIFIED BY '<strong-password-from-secret-manager>';
ALTER USER 'mcp_ex_app'@'%' REQUIRE SSL WITH MAX_USER_CONNECTIONS 5 MAX_STATEMENT_TIME 60;
GRANT SELECT, SHOW VIEW ON `app`.* TO 'mcp_ex_app'@'%';
GRANT PROCESS ON *.* TO 'mcp_ex_app'@'%';
