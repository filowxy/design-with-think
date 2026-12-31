# Changelog

All notable changes to this skill are recorded here. Format follows [Keep a Changelog](https://keepachangelog.com/); versions follow [Semantic Versioning](https://semver.org/).

## [0.1.0] — 2026-12-31

First public release, published as **`design-with-think`** (working title `ui-design-process` before publication).

### Added

- Process contract: core sentence, principles table, walkthrough with check line, decision list with traceable reasons, taste-word and statistical-basis bans, structural assumptions with an alternate track, and adaptation decisions.
- Reference teardown: measured grading (computed / measured / estimated), box coordinates for visibility claims, a rejected-assumptions list, and a per-row disposition (adopt / do-not-use / ask).
- Borrowing loop: adopt rows must land in the decision list tagged with the reference; the own render is re-measured with the same scripts into a side-by-side comparison table.
- `DESIGN.md` as the single home of design state (scales, colors, decision list, adaptation, alternate track); process tables go to `reports/`; conversation output stays short.
- Scripts: `measure.py` (colors, stroke height, radius, contrast, page capture), `lint_tables.py` (table validation, grade words, control words, borrowing loop), `check_page.py` (machine-checkable clauses with an exit-code gate).
- English edition `SKILL.en.md` with clause numbers aligned to the authoritative Chinese `SKILL.md`.
- Example: one real reference teardown (a bundled settings page) with raw measurements.
- English `README.md` rewritten around install, quickstart, a reproducible worked example, the script reference, and the project's evidence/attribution model.
- Packaging: `requirements.txt`, `.gitignore`, `examples/README.md`, and a GitHub Actions workflow that lints the bundled table, smoke-tests measurement, and runs the page gate against a clean fixture.
- `version` and `license` fields in both `SKILL.md` frontmatters.
- Optional `PW_CHANNEL` / `PW_EXECUTABLE` browser override for the two Playwright-backed scripts, so an installed Chrome/Edge can be used when the bundled Chromium cannot be downloaded.

### Design principles

- The package ships no copyable counter-example artifact. Wrong patterns are described as rules the checker enforces, never demonstrated as a complete page the agent could imitate.

### Notes

- The normative contract and the table vocabulary parsed by the scripts are Chinese. `SKILL.en.md` is a clause-aligned translation for readers; the Chinese text prevails.
- Numeric clauses marked "self-set" in `references/sources.md` still await the maintainer's ruling.
