# Owner-only collector smoke test (Qubes OS 4.3)

Target: Qubes OS 4.3.x. This procedure is reserved for the repository owner. It
cannot run in an offline development environment and must not be simulated.

## Preconditions

- Use the reviewed collector revision from D02 (issue #4).
- Keep agents and the project checkout outside dom0. Do not install the
  collector or the package in dom0.
- Use an already authorized Qubes Admin API environment. Do not grant new
  permissions for this check.
- Review the single file and verify its integrity independently first.
- Skip the test if that environment is unavailable. Record it as not run.

## Checks

From the directory containing the reviewed `collect.py`, discard private output
on the first run.

```sh
python3 -I -B collect.py >/dev/null
echo "$?"
```

Expected: `0` complete, `3` partial, `2` failed. Confirm locally that no guest
started and that the command changed no setting.

For a second run in a private terminal, count only the relevant values.

```sh
python3 -I -B collect.py | python3 -I -B -c '
import json, sys
d = json.load(sys.stdin)
print("schema", d["schema_version"], "complete", d["complete"])
print("warnings", len(d["warnings"]))
print("dom0 present", any(q["name"] == "dom0" for q in d["qubes"]))
print("classes", sorted({q["class"] for q in d["qubes"]}))
print("DispVMs", sum(q["class"] == "DispVM" for q in d["qubes"]))
print("unknown netvm", sum(q["netvm"]["origin"] == "unknown" for q in d["qubes"]))'
```

Expected:

- `dom0 present` is `False`.
- `schema` is `1`.
- `complete` is `True` only when `warnings` is `0`.
- Every warning names one field category, never a raw exception.

## Owner-only checks

These require a live host and cannot be automated here:

- Exit status matches the real completeness of the capture.
- dom0 is absent and no guest was started.
- A disposable template reference appears as a `DispVM` template when one exists.
- A partial read yields `3` with a warning and no raw daemon message.
- Known template links agree with Qubes Manager.

## Lab runner verification (2026-12-31)

An owner-only lab runner (`ol-test`, not part of this repository) exercised the
reviewed collector revision over the Qubes Admin API through a dedicated qrexec
service. It reads only its own fixed literal targets, never enumerates the host
and returns a public status with at most the affected field categories.

- Frozen revision: `collector/collect.py` SHA-256
  `d48640a9ef06a024ca4868b31c2673ead3f8e9d6b441af52800e45cf4686a8c0`, identical
  to the reviewed D02 revision on `main`. The runner rejects any other revision
  (client exit 4) until the owner updates and re-validates it.
- Observed: result `pass` with no affected field and client exit 0. The runner
  did not report a partial read.
- Environment note: run the client from a plain development shell. A shell that
  inherits `QREXEC_REMOTE_DOMAIN` makes the same file take its server path and
  exit 2, so clear that variable first.
- Still unverified by the runner: a live DispVM and its disposable template
  reference, a real partial read, dom0 exclusion across the full domain set,
  the remaining guest classes, inherited NetVM and the vault role. Synthetic
  doubles cover the DispVM and partial-read paths in `tests/test_dispvm.py`.

An optional integration test, `tests/test_integration.py`, checks the frozen
revision and the client status mapping. It is disabled by default and runs only
with `DAEDALUS_INTEGRATION=1` in the owner's authorized qube.

A `pass` applies to the frozen revision only. Any change to the collector
invalidates the runner until the owner updates and re-validates it.

## Reporting

Record only the Qubes version, the exit status and field categories. Keep names,
counts and topology private. Never attach an inventory or a generated report.
