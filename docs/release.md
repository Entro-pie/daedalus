# Release procedure

Owner-only. Daedalus is never published automatically.

1. Confirm `main` is green: `python3 -m unittest discover -s tests -v` and the
   GitHub Actions matrix for Python 3.10–3.14.
2. Confirm the working tree is clean and `git diff --check` passes.
3. Update the version in `pyproject.toml`, `src/daedalus/__init__.py` and the
   README title. For the first final release, set `0.1.0`.
4. Move the `Unreleased` notes in [CHANGELOG.md](../CHANGELOG.md) under the new
   version heading with the release date.
5. Build the distribution locally and inspect its contents. Do not publish.
6. Tag the commit and create the GitHub release. Only the maintainer does this.
7. Publish to an index only after the tag and release are reviewed.

Never publish from a dirty tree, never skip the test suite and never attach real
inventories to a release.
