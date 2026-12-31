# Offline dependency map

Run `python3 run.py map examples/alerts.json > map.html` in a development qube. Open map.html locally. Follow a NetVM or template link to highlight its target. Tab and Enter work with standard browser links. Use browser Back to retrace a path.

Aliases are the default. Add `--private` only for local inspection of real names. Both views expose topology and classes, omit role and backup checks and show configured relationships only. Treat the HTML as private. No scripts or external resources are required.

Exit 3 produces a partial map. Unknown indicates a failed read, Missing refers to an absent target, None means no configured link. Invalid input returns 2 without a map. Use a fresh output filename because shell redirection truncates an existing file.
