# Reference settings page - reproduction note

This directory is a complete teardown written to disk, following the process of 2.5 to 2.17.

- `reference.html`: the reference source file, openable in a browser; `reference.png` is its 775x922 screenshot.
- `colors.json` / `text.json` / `radius.json` / `contrast.json` / `dominant.json`: raw `scripts/measure.py` output; the commands and box coordinates are in the rows of `teardown-table.md`.
- `teardown-table.md`: the six-column teardown table from 2.6, disposition = adopt / do not use / ask, with a measurement grade on every value.

Reproduce: rerun the `scripts/measure.py` subcommands on `reference.png` with the box coordinates from `teardown-table.md` and the values should match; any disagreement goes into the recheck list.
