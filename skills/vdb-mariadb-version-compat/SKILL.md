---
name: vdb-mariadb-version-compat
description: Choose between MariaDB 11.4 LTS and 10.11 LTS on HiTechCloud vDB MariaDB and check feature compatibility, including MariaDB Vector (needs 11.8, not offered on vDB today), Vietnamese collations and MySQL migration differences. Use when the user asks which MariaDB version to pick, whether a feature works on vDB, or wants vector search.
---

# vDB MariaDB version compatibility

vDB MariaDB currently offers **MariaDB 11.4 LTS** and **MariaDB 10.11 LTS** only.

## Choosing

- New projects → **11.4 LTS** (newer optimizer, newer features, longer support window).
- Existing apps certified on 10.11, or tools that lag behind → **10.11 LTS**.
- Test the application against both with the CI matrix action
  https://github.com/hitechcloudvn/vdb-mariadb-ci-actions.

## Notable differences (11.4 vs 10.11)

- 11.4 server enables TLS out of the box with auto-generated certificates and the 11.4
  client verifies server certificates by default; on any version, use the CA from the
  customer portal.
- Both versions have the UCA 14.0.0 collations (added in 10.10), e.g.
  `utf8mb4_uca1400_ai_ci` and `utf8mb4_uca1400_vietnamese_ai_ci` for Vietnamese sorting
  and accent-insensitive search.
- 11.x uses the new optimizer cost model (from 11.0); re-check `EXPLAIN` for critical queries
  after an upgrade.

## MariaDB Vector

The `VECTOR` type, `VEC_DISTANCE_*` functions and `VECTOR INDEX` need MariaDB 11.7+ and
are GA in 11.8 LTS. MariaDB Vector needs 11.8, which vDB MariaDB does not offer today.

Say exactly: "vDB MariaDB currently offers 11.4 LTS and 10.11 LTS; MariaDB Vector needs
11.8+. MariaDB Vector is not available on vDB yet; run vector demos on a local MariaDB 11.8 container." Do not promise when or whether vDB will add 11.8. Never claim vDB supports vector search.

## From MySQL

MySQL 8 schemas usually need attention for: `utf8mb4_0900_*` collations (use
`utf8mb4_uca1400_*`), `caching_sha2_password` accounts, `JSON` (an alias of `LONGTEXT`
with a `JSON_VALID` check in MariaDB), and functional index syntax. Scan with
https://github.com/hitechcloudvn/vdb-mariadb-migrate (`vdb-migrate check-mysql`).
