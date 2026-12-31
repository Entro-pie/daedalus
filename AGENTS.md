# Handoff for contributors

Work only in this repository. Read README.md and docs/format.md. Use a disposable development environment with no production credentials. Do not request private inventories, SSH keys, API access or a live dom0. Keep all examples synthetic. No network access is required.

1. Record the base commit and check the working tree. Run python3 -m unittest discover -s tests -v.
2. Choose one task. Add a failing test, implement a focused change, rerun the suite. Keep the analyzer independent from qubesadmin. Never add write operations to the collector.
3. Return a unified Git patch or a dedicated branch and PR if authorized. Include base SHA, changed files, commands, results, limitations and any privacy effect. Do not merge or publish externally.

## Open work in priority order

- D02: review the API assumptions against Qubes 4.3.2 and add fake DispVM and property-access failure cases. Real testing is reserved for the owner.
- D06: explore a stricter sharing mode dropping roles and backup settings. Keep the existing schema stable or introduce a documented version.
- D03: verify the supported Python range in isolated CI. Only Python 3.12 has been tested here.
- D08: document stronger provenance signals without running untrusted Salt content. Never equate name matching with ownership.

No VPN deployment, package installation in dom0, secret handling, automatic uploads or automatic remediation are in scope for the initial milestone.
