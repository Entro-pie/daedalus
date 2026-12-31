---
name: daedalus-collector
description: Review read-only Qubes collector changes using synthetic domains and property failures.
---

Read collector/collect.py and docs/format.md. Run python3 -m unittest discover -s tests -v before edits.

Build an in-memory domain with a failing start method. Check that dom0 is skipped before property access. Exercise AppVM, DispVM and StandaloneVM with inherited, explicit and unreadable NetVM values. Raise a unique sentinel exception from one property at a time. Validate each result through daedalus.model.validate. Assert that only the affected field is unknown and the sentinel never appears in serialized data.

Repeat the suite. Report the synthetic cases and any remaining API assumptions. Leave live testing to the owner. Never install code in dom0.
