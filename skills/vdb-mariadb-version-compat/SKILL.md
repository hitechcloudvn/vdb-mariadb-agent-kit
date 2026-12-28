---
name: vdb-mariadb-version-compat
description: Choose between MariaDB 11.8 LTS, 11.4 LTS and 10.11 LTS on HiTechCloud vDB MariaDB and check feature compatibility, including MariaDB Vector (needs 11.8), Vietnamese collations and MySQL migration differences. Use when the user asks which MariaDB version to pick, whether a feature works on vDB, or wants vector search.
---

# vDB MariaDB version compatibility

vDB MariaDB offers **MariaDB 11.8 LTS**, **11.4 LTS** and **10.11 LTS**.

Ordering note: when ordering through the User API or Terraform, the order form currently
lists option ids for 11.4 and 10.11 only. For 11.8, choose it in the customer portal
(https://my.hitechcloud.vn) or ask support. Never invent an option id.

## Choosing

- Vector search / AI features (`VECTOR`, `VEC_DISTANCE_*`) → **11.8 LTS**.
- Other new projects → **11.8 LTS** or **11.4 LTS** (newer optimizer and features).
- Existing apps certified on 10.11, or tools that lag behind → **10.11 LTS**.
- Test the application against every version you may use with the CI matrix action
  https://github.com/hitechcloudvn/vdb-mariadb-ci-actions.

## Notable differences

- 11.4+ servers enable TLS out of the box with auto-generated certificates and 11.4+
  clients verify server certificates by default; on any version, use the CA from the
  customer portal.
- All three versions have the UCA 14.0.0 collations (added in 10.10):
  - `utf8mb4_uca1400_vietnamese_ai_ci`: Vietnamese alphabet order; ignores tone marks and
    case, but đ, ă, â, ê, ô, ơ, ư stay distinct letters (`'pho' <> 'phở'`,
    `'nguyen' <> 'Nguyễn'`, `'nguyên' = 'Nguyễn'`).
  - `utf8mb4_uca1400_ai_ci`: ignores all marks (`'pho' = 'phở'`) — use it for mark-free
    search, e.g. users typing without diacritics.
- 11.x uses the new optimizer cost model (from 11.0); re-check `EXPLAIN` for critical
  queries after upgrading from 10.11.

## MariaDB Vector

The `VECTOR` type, `VEC_DISTANCE_*` functions and `VECTOR INDEX` need MariaDB 11.7+ and
are GA in 11.8 LTS. MariaDB Vector needs 11.8: on vDB, use an 11.8 service; on 10.11 or
11.4 these statements fail with a syntax error.

Say: "vDB MariaDB offers 11.8 LTS, 11.4 LTS and 10.11 LTS; MariaDB Vector needs 11.8."
For local development keep a MariaDB 11.8 container; moving to vDB only changes the DSN.

## From MySQL

MySQL 8 schemas usually need attention for: `utf8mb4_0900_*` collations (use
`utf8mb4_uca1400_*`), `caching_sha2_password` accounts, `JSON` (an alias of `LONGTEXT`
with a `JSON_VALID` check in MariaDB), and functional index syntax. Scan with
https://github.com/hitechcloudvn/vdb-mariadb-migrate (`vdb-migrate check-mysql`).
