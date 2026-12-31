---
name: daedalus-privacy
description: Check Daedalus exports, reports and visualizations for identifying metadata before review.
---

Use examples/alerts.json and a temporary synthetic copy with a unique name and dangling reference. Run python3 run.py export examples/alerts.json --sanitize and compare with private output locally. Check every rendered surface including embedded data, error messages and graph labels.

Run python3 run.py export --help to identify supported modes. For strict output, verify omitted roles and backup fields, no associated diagnostics and empty stdout on a partial inventory. Check invalid combinations return 2. Confirm that remaining topology and classes are disclosed in documentation.

Add regression tests and run python3 -m unittest discover -s tests -v. Report residual identification risks. Never upload real examples or generated reports.
