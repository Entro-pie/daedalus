# Security policy

## Scope

Daedalus is an offline, read-only analyzer of a Qubes OS inventory. It does not
contact Qubes, start guests, change settings or send data anywhere. The
experimental collector reads VM metadata through the Qubes Admin API and never
writes.

## Reporting a vulnerability

Report suspected vulnerabilities privately through GitHub's private
vulnerability reporting on this repository. Do not open a public issue for a
security problem, and do not include real inventories, host names or other
identifying data. Use synthetic reproductions only.

## In scope

- A way to make the analyzer write to a Qubes host or to the network.
- A leak of real names, roles or backup settings in a pseudonymized output.
- A crash or code execution triggered by a crafted inventory file.

## Out of scope

- The absence of live Qubes validation of the collector (tracked as issue #4).
- Identification that remains after pseudonymization by design (topology,
  classes and roles in the sanitized report). See
  [docs/format.md](docs/format.md).

## Supported versions

The 0.1.0 alpha line receives security fixes. There is no long-term support
commitment yet.
