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

## Reporting

Record only the Qubes version, the exit status and field categories. Keep names,
counts and topology private. Never attach an inventory or a generated report.
