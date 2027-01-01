# Contributing

Thanks for helping improve `design-with-think`.

## Before you change a clause

`SKILL.md` is the process contract and the only language edition. Its clause numbers (`0.1`-`0.33`, `1.1`-`1.11`, `2.1`-`2.17`, `3.1`-`3.4`, `4.1`-`4.21`, `5.1`-`5.7`, `6.1`-`6.6`) are referenced by:

- `scripts/lint_tables.py` and `scripts/check_page.py` (rule ids and doc comments),
- `references/audit-report.md`, `references/output-tables.md`, `references/sources.md`, `references/learned.md`,
- the tables in `examples/`.

So a clause change is a small project, not a one-line edit:

1. Change `SKILL.md`.
2. Update every script rule, `references/` entry and example that cites the clause.
3. Keep the table headers in `references/output-tables.md` identical to the words `scripts/lint_tables.py` parses; a renamed header silently disables its rules.
4. Add a `CHANGELOG.md` entry.
5. Run the checks below.

Typos, clarifications that do not change meaning, README and packaging fixes do not need a new clause number.

## Language

The repository is English-only: contract, references, examples, script output and table vocabulary. A Chinese term in a table cell is a violation of the shared vocabulary, not a translation choice.

## Run the checks locally

```bash
pip install -r requirements.txt
python -m playwright install chromium

python -m py_compile scripts/measure.py scripts/lint_tables.py scripts/check_page.py
python scripts/lint_tables.py "examples/reference-settings/teardown-table.md"
python scripts/lint_tables.py examples/audit-report-min.md --audit
python scripts/measure.py contrast "#33c192" "#ffffff"
python scripts/check_page.py examples/check-page/clean.html   # positive fixture: exit 0
```

The bundled teardown table must lint clean (exit 0), the bundled audit product must pass `--audit` (exit 0), and the positive fixture must pass the page gate (exit 0). On a real deliverable, `check_page.py` must exit 0 before delivery and non-zero when it finds violations. If the bundled Chromium cannot be downloaded, set `PW_CHANNEL=chrome` (or `msedge`) or `PW_EXECUTABLE=/path/to/browser`.

To confirm a rule still fires, break a fixture copy on purpose (drop a section, leave a grade blank, write "suggest adding a check" in the rerun column) and check that `--audit` exits 1.

Do not add a complete "bad page" / counter-example artifact to the skill. Describe the violation as a rule instead; a concrete wrong implementation can be copied by the model. Detection rules inside the checker are fine — they are enforcement, not an example.

## What belongs where

- **Process contract** → `SKILL.md` only.
- **Practices learned from a reference or review** → `references/learned.md`, with source, scope and confidence. They are not promoted to clauses unless the maintainer names them for promotion.
- **Provenance of numeric clauses** → `references/sources.md`. Mark self-set values honestly; do not dress them up as standards.
- **Table formats and validation rules** → `references/output-tables.md`.
- **The audit deliverable's required sections and fields** → `references/audit-report.md`.
- **What a measurement command actually does** → `references/measure.md`.
- **DESIGN.md content** → nowhere in this repository: the project's design language is written and refreshed by impeccable's `document`; this skill reads it, records deviations and registers update items (clauses 0.30, 0.33, Section 6).

## Style

- Keep the contract terse and prescriptive; the skill's voice is "must / must not", not advice prose.
- Do not add a rule without a way to check it, or mark clearly that it is agent-enforced only.
- No invented measurements in docs or examples. If a value was estimated, label it as an estimate.

By contributing, you agree your contributions are licensed under the Apache License 2.0.
