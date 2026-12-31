# Contributing to Daedalus

Daedalus is an offline, read-only analyzer. Contributions must keep it that way.
Read [AGENTS.md](AGENTS.md) and [docs/format.md](docs/format.md) first.

## Ground rules

- Work in a disposable environment with no production credentials.
- Keep all examples synthetic. Never attach a real inventory, report or map.
- Do not add network access, telemetry or Qubes write operations.
- Keep the analyzer independent from `qubesadmin`; never add write operations to
  the collector.
- Never equate a name match with ownership.

## Workflow

1. Record the base commit and check the working tree.
2. Run `python3 -m unittest discover -s tests -v`.
3. Add a failing test, implement a focused change, rerun the suite.
4. Run `git diff --check` and inspect every staged path, including generated
   artifacts.
5. Open a pull request against `main`. Leave merges and releases to the
   maintainer.

## Tests

- `python3 -m unittest discover -s tests -v`
- `python3 run.py doctor examples/demo.json`
- Check CLI statuses 0, 1, 2 and 3 and test stdout and stderr separately.
- List the Python versions actually exercised. Distinguish local results, CI
  results and live host observations.

## Reporting security issues

See [SECURITY.md](SECURITY.md). Do not open a public issue for a security
problem.
