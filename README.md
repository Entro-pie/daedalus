# Daedalus 0.1.0a1

Offline, read-only analysis of a Qubes OS inventory. Python 3.10+ target. CI exercises Python 3.10–3.14 with synthetic data. No external runtime dependencies for analysis. No Qubes machine is needed to work on this repository.

## Install

From a source checkout, run without installing:

```sh
python3 -m unittest discover -s tests -v
python3 run.py doctor examples/demo.json
```

Or install the package and use the `daedalus` console entry point:

```sh
python3 -m pip install .
daedalus doctor examples/demo.json
```

The experimental collector is not installed; run it from the checkout. See [docs/format.md](docs/format.md) for the inventory schema and [docs/release.md](docs/release.md) for the release procedure.

## First run

From the repository root, as a regular user in a development environment:

```sh
python3 -m unittest discover -s tests -v
python3 run.py inventory examples/demo.json
python3 run.py network trace examples/demo.json --from demo
python3 run.py network graph examples/demo.json
python3 run.py templates graph examples/demo.json
python3 run.py doctor examples/demo.json
python3 run.py report examples/alerts.json --sanitize
python3 run.py map examples/alerts.json > map.html
```

The example [report](docs/example-report.md) shows a connected vault, a cycle, an invalid network provider and a backup exclusion. The following two commands deliberately return status 1.

```sh
python3 run.py doctor examples/alerts.json --json
python3 run.py diff examples/demo.json examples/alerts.json
```

Use `python3 run.py export examples/demo.json --sanitize` for pseudonyms or `--private` for full names. Both write to stdout. Treat all output as private until reviewed. Templates, roles, class and graph structure can identify a system. Pseudonyms are deterministic for the same set of names, not stable across changes. Compare private snapshots locally by exact name. Do not compare separately pseudonymized snapshots. The diff never infers deletion or renaming.

`python3 run.py conventions examples/demo.json` reports a few Qusal-style name pairs only when the matching template relationship exists. It cannot infer provenance. No Salt execution or Qusal dependency. The console entry point after an optional package installation is `daedalus`.

## Boundaries

- The analyzer never contacts Qubes, starts guests, queries a VPN, checks actual backup contents or changes settings. A graph is a dependency map, not a traffic test.
- The [experimental collector](collector/collect.py) is separate from the Python package. It uses the Qubes Admin API. Test doubles cover partial reads, but no real host has validated it. Review its small source independently before considering a local test. Do not transfer a project archive or an agent runtime into dom0.
- The collector excludes dom0, reads VM metadata only and accepts repeatable explicit vault roles via `--vault NAME`. It emits private JSON to stdout. Do not save raw output in the repository. Treat enumeration as a point-in-time best effort, not an atomic snapshot.
- Exit codes: 0 completed, 1 findings in doctor, unresolved traces or differences in diff, 2 invalid input or usage, 3 partial data (takes precedence). A valid report can contain findings. Review stdout even on status 3.
- [Schema notes](docs/format.md) · [Agent handoff](AGENTS.md) · [Passage de relais en français](docs/reprise.md) · [Changelog](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md) · [Roadmap](docs/roadmap.md).

Public alpha under the [MIT license](LICENSE). Use synthetic data for public issues and pull requests. See [contributor guidance](AGENTS.md). No Qusal implementation is bundled.

## Limited sharing

Use `python3 run.py report examples/alerts.json --strict` or
`python3 run.py export examples/alerts.json --strict` for complete inputs only.
The strict view uses pseudonyms and drops role and backup configuration before
rendering. Those checks cannot run on the reduced data. Review the original
privately first. Strict mode refuses partial input (exit 3 with empty stdout)
so it cannot silently erase warnings or mark an incomplete capture as complete.
Schema v1 is unchanged. Classes, relationships and network settings can still
identify a system. Never publish real captures automatically.
