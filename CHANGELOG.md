# Changelog

All notable changes to this skill are recorded here. Format follows [Keep a Changelog](https://keepachangelog.com/); versions follow [Semantic Versioning](https://semver.org/).

## [0.3.0] — 2027-01-01

One vocabulary everywhere, and `DESIGN.md` demoted from baseline to shared language.

### Changed

- **English only.** `SKILL.md` is now the single edition; `SKILL.en.md` is gone. References, examples, script output, table vocabulary and the README share one set of words, `scripts/lint_tables.py` parses the English headers and grade words (`computed` / `measured` / `estimated` / `unmeasured` / `insufficient`, `measured` / `source` / `inferred`), and the bundled teardown table is now `examples/reference-settings/teardown-table.md`.
- **Clause 0.30 rewritten: `DESIGN.md` is a living design language, not a yardstick.** It carries the term table, the value sets the terms resolve to, and `Map:` lines; it is not a benchmark, not a frozen baseline and not a compliance gate, and it may not be cited to reject a decision the core sentence, principles and walkthrough support. Version anchors, `[D-n]` ids and line-number citations are forbidden, and the file keeps whatever canonical format the project or impeccable already writes.
- **Clause 0.33 added: design-language update item.** A five-column table (id, term or entry, what DESIGN.md says, what the code or artifact does with a grade, change = add / modify / remove) replaces the old "missing or contradictory design file becomes a pending item" rule. Update items are drift records: they never block delivery and are never closed by renaming the product's parts to match a stale document.
- **Clause 1.8** now reads `DESIGN.md` for terms and values, requires an update item plus a `document` hand-off when it has drifted, and forbids rewriting the document silently to match the code.
- **Section 6 rewritten as an impeccable handoff contract.** Impeccable owns review and polish and the three document commands — `init` (PRODUCT.md), `extract` (tokens and components), `document` (DESIGN.md) — each with one trigger, input and output in clause 6.2, a fixed order in 6.3, handover artifacts in 6.4, and a precedence ladder in 6.5 where product facts beat any document and `DESIGN.md` fixes terminology only. `document` must not overwrite an existing file without the user's refresh / overwrite / merge answer.
- **Clause 5.1** splits the output: task artifacts (walkthrough, teardown, decision list, adaptation, alternate track) go to `reports/`, design language goes to `DESIGN.md` through `document`.

### Added

- **`references/audit-report.md`**: a `Design language` section holding the terms in use and the update items, a four-line declaration whose first line records what `DESIGN.md` gave and what it lacked, and an explicit ban on "the document is dead / out of date, ignore it" conclusions.
- **`scripts/lint_tables.py` R15**: update items must use add / modify / remove, carry an evidence grade and name a location.
- **`references/output-tables.md`**: the borrowing comparison table and the full audit-table header list.

### Removed

- `SKILL.en.md` (merged into the English `SKILL.md`), the Chinese teardown table, and every Chinese example and script message.

## [0.2.0] — 2027-01-01

Tightens how the skill couples to a real project's design file and to an audit-type skill, based on a full UI audit of a shipping desktop app.

### Added

- **Clause 0.31 Evidence grade** — every claim about the current interface is graded measured / source / inferred; inferred may not enter a "pass" conclusion.
- **Clause 0.32 Pending item** — five columns including the consequence of not deciding; a pending item with no consequence is not a pending item.
- **Clause 1.9 + `references/audit-report.md`** — the audit deliverable's required sections, the four-line declaration, the four audit tables, coverage/omission reconciliation, and a 12-dimension state-coverage minimum set.
- **Clause 1.11 Machine-check degradation** — "machine check not run" is no longer a resting state: unrun rules, substitute evidence, and a rerun command with a pass condition are all required.
- **Section 6 Handing off to other skills** — ownership split, call order against the two-line review, handover artifacts, and a six-level conflict precedence with a hard accessibility floor.
- **`scripts/lint_tables.py --audit`** (R9–R14) — checks audit sections, table headers, the declaration, pending-item consequences, evidence grades, and rerun commands.
- **`examples/audit-report-min.md`** — the smallest passing audit product; the fixture for the new gate.

### Changed

- **Clause 0.30** — `DESIGN.md` now carries a version line and `[D-n]` anchors, citation reads `DESIGN.md@version[D-n]`, `Map:` lines point at where scales and colors really live (same shape as impeccable's design-map), and a missing or contradictory design file becomes a pending item instead of a silent workaround. Line numbers may no longer serve as anchors. (Superseded in 0.3.0: the anchors are gone and the file is a language, not a baseline.)
- **Clause 1.7** — a partial machine run is booked as what actually ran, not as "not run".
- **Clause 1.8** — reading a `DESIGN.md` includes the files it maps to; a missing scale or color becomes a pending item rather than an invented value.
- **Clause 1.10** — an audit-type skill in play routes through Section 6.
- `references/output-tables.md` and `examples/README.md` document the new tables and fixture.
- The English edition mirrors every added and changed clause. (Merged into the English `SKILL.md` in 0.3.0.)

## [0.1.0] — 2026-12-31

First public release, published as **`design-with-think`** (working title `ui-design-process` before publication).

### Added

- Process contract: core sentence, principles table, walkthrough with check line, decision list with traceable reasons, taste-word and statistical-basis bans, structural assumptions with an alternate track, and adaptation decisions.
- Reference teardown: measured grading (computed / measured / estimated), box coordinates for visibility claims, a rejected-assumptions list, and a per-row disposition (adopt / do-not-use / ask).
- Borrowing loop: adopt rows must land in the decision list tagged with the reference; the own render is re-measured with the same scripts into a side-by-side comparison table.
- `DESIGN.md` as the single home of design state (scales, colors, decision list, adaptation, alternate track); process tables go to `reports/`; conversation output stays short.
- Scripts: `measure.py` (colors, stroke height, radius, contrast, page capture), `lint_tables.py` (table validation, grade words, control words, borrowing loop), `check_page.py` (machine-checkable clauses with an exit-code gate).
- English edition `SKILL.en.md` with clause numbers aligned to the authoritative Chinese `SKILL.md` (removed in 0.3.0).
- Example: one real reference teardown (a bundled settings page) with raw measurements.
- English `README.md` rewritten around install, quickstart, a reproducible worked example, the script reference, and the project's evidence/attribution model.
- Packaging: `requirements.txt`, `.gitignore`, `examples/README.md`, and a GitHub Actions workflow that lints the bundled table, smoke-tests measurement, and runs the page gate against a clean fixture.
- `version` and `license` fields in both `SKILL.md` frontmatters.
- Optional `PW_CHANNEL` / `PW_EXECUTABLE` browser override for the two Playwright-backed scripts, so an installed Chrome/Edge can be used when the bundled Chromium cannot be downloaded.

### Design principles

- The package ships no copyable counter-example artifact. Wrong patterns are described as rules the checker enforces, never demonstrated as a complete page the agent could imitate.

### Notes

- The normative contract and the table vocabulary parsed by the scripts were Chinese, with `SKILL.en.md` as a clause-aligned translation. (0.3.0 made the repository English-only.)
- Numeric clauses marked "self-set" in `references/sources.md` still await the maintainer's ruling.
