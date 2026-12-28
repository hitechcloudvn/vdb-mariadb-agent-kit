# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.1.1] - 2026-12-29

### Changed
- Skills: MariaDB 11.8 LTS is selectable in the vDB order form and API (no longer "portal or support only").
- version-compat skill: precise semantics of `utf8mb4_uca1400_vietnamese_ai_ci` vs `utf8mb4_uca1400_ai_ci`.

## [0.1.0] - 2026-12-29

### Added
- `vdb-agent-kit` CLI: `grants`, `validate`, `lint-skills`, `roles`.
- Roles `readonly`, `explain`, `migrator` with `REQUIRE SSL`, `MAX_USER_CONNECTIONS`, statement limits.
- SQL templates, four HiTechCloud agent skills, step-by-step agent guide (EN/VI).
- CI: lint, unit tests, integration tests on MariaDB 10.11, 11.4 and 11.8 with TLS.
