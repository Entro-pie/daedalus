# Changelog

All notable changes to Daedalus are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). The public alpha line
uses semantic versioning.

## 0.1.0a1 — 2026-12-31

First public alpha of the 0.1.0 line: offline, read-only analysis of a Qubes OS
inventory.

### Added

- Inventory v1 schema with a strict validator and deterministic pseudonyms.
- CLI commands: `inventory`, `doctor`, `report`, `export`, `diff`, `network`,
  `templates`, `conventions` and `map`.
- Diagnostics for missing templates, missing or disabled network providers,
  network and template cycles, connected vaults and backup exclusions.
- Strict sharing mode (`--strict`) for `export` and `report`: pseudonyms, role
  and backup settings dropped, partial inventories refused with exit 3 and empty
  stdout.
- Offline HTML dependency map (`map`) with pseudonyms by default, no scripts and
  no external resources.
- Experimental read-only collector (`collector/collect.py`) for the Qubes Admin
  API, with partial-read handling and dom0 exclusion.
- Contributor skills, handoff notes and an owner-only collector smoke test.

### Security

- No network access, no telemetry and no Qubes write operations.
- The analyzer is independent from `qubesadmin`; the collector never starts a
  guest and never changes a setting.

### Known limitations

- The collector has not been validated on a real Qubes host (issue #4).
- Python 3.10–3.14 are exercised in CI; only 3.13 has been run locally here.
- Provenance hints are naming coincidences, never ownership (issue #7).

## Unreleased

See [docs/roadmap.md](docs/roadmap.md) for the 0.2.0 plan.
