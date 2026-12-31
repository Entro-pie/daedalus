# Inventory v1

The reference validator is src/daedalus/model.py. Input is a regular UTF-8 JSON file, at most 2 MiB. Duplicate keys, unrecognized fields, duplicate names and inconsistent warnings are errors. No arbitrary text fields. See examples/demo.json.

- Root: schema_version (integer 1), complete (boolean), qubes (1–1024 objects), warnings (list).
- Names: ASCII letter then up to 62 letters, digits, underscores or hyphens. Names are case sensitive. Unusual names outside this subset fail validation.
- Each qube has name, class (AppVM, DispVM, TemplateVM, StandaloneVM, AdminVM or Unknown), template (name or null), provides_network (boolean or null) and netvm.
- netvm.origin is explicit, inherited or unknown. netvm.value is the effective name or null. Unknown always uses null with a warning. A known null indicates no provider configured, which is not evidence that the qube has no network hardware.
- Optional role is vault, supplied explicitly. Absence of the role disables the vault-specific finding. Optional include_in_backups is boolean or null. False prompts review and does not prove a missing backup.
- Each warning has qube and field. One warning per unknown field. An unreadable template uses null and a warning; a known null has no warning. Complete is false exactly when warnings exist. Unknown is never a clean check. A missing referenced node is a diagnostic rather than a schema error.
- The report shows a dash for null templates; consult warnings for unavailable properties. Edges point from a consumer to its provider or template. An unresolved link is shown even if the target is missing.

The prototype does not infer a live VPN state or apply policies. If you add fields, test their behavior in validation, sanitized exports, warnings, reports, comparisons and upgrade paths.
