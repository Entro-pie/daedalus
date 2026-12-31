# Roadmap

## 0.1.0 (current alpha)

Offline, read-only inventory analysis, diagnostics, strict sharing, the offline
HTML map and the experimental collector. See [CHANGELOG.md](../CHANGELOG.md).

## 0.2.0

- D09 (issue #8): keyboard navigation and richer offline browsing of network and
  template paths, still without external assets.
- Optional schema v2 exploration for Qubes tags or labels, with a documented
  migration, only if a trusted source can be collected offline.
- A `not_a_template` diagnostic when a template reference points to a qube that
  is not a `TemplateVM`.
- Broader collector coverage once a real Qubes 4.3 host is available.
