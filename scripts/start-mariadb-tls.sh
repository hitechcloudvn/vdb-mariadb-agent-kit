#!/usr/bin/env bash
# Start a throwaway MariaDB container with TLS for local/CI integration tests.
# usage: scripts/start-mariadb-tls.sh <version> <host-port> <cert-dir>
# Root password comes from MARIADB_ROOT_PASSWORD (a throwaway value in CI).
set -euo pipefail

version="${1:?version, e.g. 11.4}"
port="${2:?host port}"
certs="${3:?certificate directory}"
: "${MARIADB_ROOT_PASSWORD:?set MARIADB_ROOT_PASSWORD}"
name="vdb-agent-kit-${version//./-}"

mkdir -p "$certs"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj "/CN=test-ca" \
  -keyout "$certs/ca-key.pem" -out "$certs/ca.pem" 2>/dev/null
openssl req -newkey rsa:2048 -nodes -subj "/CN=localhost" \
  -keyout "$certs/server-key.pem" -out "$certs/server.csr" 2>/dev/null
printf 'subjectAltName=DNS:localhost,IP:127.0.0.1\n' > "$certs/san.ext"
openssl x509 -req -in "$certs/server.csr" -CA "$certs/ca.pem" -CAkey "$certs/ca-key.pem" \
  -CAcreateserial -days 2 -extfile "$certs/san.ext" -out "$certs/server.pem" 2>/dev/null
chmod 644 "$certs"/*.pem

docker rm -f "$name" >/dev/null 2>&1 || true
docker run -d --name "$name" -p "127.0.0.1:${port}:3306" \
  -e MARIADB_ROOT_PASSWORD \
  -v "$certs:/etc/mysql/certs:ro" \
  "mariadb:${version}" \
  --ssl-ca=/etc/mysql/certs/ca.pem \
  --ssl-cert=/etc/mysql/certs/server.pem \
  --ssl-key=/etc/mysql/certs/server-key.pem >/dev/null

for _ in $(seq 1 60); do
  if docker exec "$name" healthcheck.sh --connect --innodb_initialized >/dev/null 2>&1; then
    echo "mariadb:${version} ready on 127.0.0.1:${port}"
    exit 0
  fi
  sleep 2
done
docker logs "$name" >&2
exit 1
