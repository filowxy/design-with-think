# Contributing

Thanks for helping improve `design-with-think`.

## Before you change a clause

`SKILL.md` is the normative contract. Its clause numbers (`0.1`–`0.30`, `1.1`–`1.8`, `2.1`–`2.17`, `3.1`–`3.4`, `4.1`–`4.21`, `5.1`–`5.7`) are referenced by:

- `SKILL.en.md` (numbers must stay aligned),
- `scripts/lint_tables.py` and `scripts/check_page.py` (rule IDs and doc comments),
- `references/sources.md` and `references/learned.md`,
- the tables in `examples/`.

So a clause change is a small project, not a one-line edit:

1. Change the Chinese `SKILL.md` first (it prevails).
2. Apply the matching change to `SKILL.en.md` with the same number.
3. Update any script rule, `references/` entry, and example that cites the clause.
4. Add a `CHANGELOG.md` entry.
5. Run the checks below.

Typos, clarifications that do not change meaning, README and packaging fixes do not need a new clause number.

## Run the checks locally

```bash
pip install -r requirements.txt
python -m playwright install chromium

python -m py_compile scripts/*.py
python scripts/lint_tables.py "examples/reference-settings/拆解表.md"
python scripts/measure.py contrast "#33c192" "#ffffff"
python scripts/check_page.py examples/check-page/clean.html   # positive fixture: exit 0
```

The bundled teardown table must lint clean (exit 0), and the positive fixture must pass the page gate (exit 0). On a real deliverable, `check_page.py` must exit 0 before delivery and non-zero when it finds violations. If the bundled Chromium cannot be downloaded, set `PW_CHANNEL=chrome` (or `msedge`) or `PW_EXECUTABLE=/path/to/browser`.

Do not add a complete "bad page" / counter-example artifact to the skill. Describe the violation as a rule instead; a concrete wrong implementation can be copied by the model. Detection rules inside the checker are fine — they are enforcement, not an example.

## What belongs where

- **Process contract** → `SKILL.md` / `SKILL.en.md` only.
- **Practices learned from a reference or review** → `references/learned.md`, with source, scope and confidence. They are not promoted to clauses unless the maintainer names them for promotion.
- **Provenance of numeric clauses** → `references/sources.md`. Mark self-set values honestly; do not dress them up as standards.
- **Table formats and validation rules** → `references/output-tables.md`.
- **What a measurement command actually does** → `references/measure.md`.

## Style

- Keep the contract terse and prescriptive; the skill's voice is "must / must not", not advice prose.
- Do not add a rule without a way to check it, or mark clearly that it is agent-enforced only.
- No invented measurements in docs or examples. If a value was estimated, label it as an estimate.

By contributing, you agree your contributions are licensed under the Apache License 2.0.
