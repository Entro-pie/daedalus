# Owner-only collector smoke test

Use the reviewed collector revision from D02. Keep agents and the project checkout outside dom0. Review the single file and verify its integrity independently before using an already authorized Qubes Admin API environment. Skip the test if that environment is unavailable. Do not grant new permissions for this check.

From the directory containing the reviewed collect.py, discard private output on the first run.

```sh
python3 -I -B collect.py >/dev/null
echo "$?"
```

0 means complete, 3 partial and 2 failed. Check locally that no guests started. For a second run in a private terminal, count only the relevant values.

```sh
python3 -I -B collect.py | python3 -I -B -c '
import json, sys
d = json.load(sys.stdin)
print("complete", d["complete"], "warnings", len(d["warnings"]))
print("dom0 present", any(q["name"] == "dom0" for q in d["qubes"]))
print("DispVMs", sum(q["class"] == "DispVM" for q in d["qubes"]))'
```

Expect dom0 absent. Zero disposable VMs means that case remains untested. Locally compare known template links with Qubes Manager. Only record version, status and field categories after review. Keep names, counts and topology private.
