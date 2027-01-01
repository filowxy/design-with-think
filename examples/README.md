# Examples

## `reference-settings/` - a measured reference teardown

A complete, reproducible pass of the reference workflow (SKILL.md 2.5-2.17) on one bundled settings page.

| File | What it is |
|---|---|
| `reference.html` | The reference page source; open it in a browser. |
| `reference.png` | Its 775x922 screenshot, the object being measured. |
| `teardown-table.md` | The six-column teardown table: element, role, structure or control form, measurements, behavior, disposition. |
| `colors.json` | Raw `measure.py colors` output. |
| `text.json` | Raw `measure.py text` output (stroke heights, ink boxes). |
| `radius.json` | Raw `measure.py radius` output. |
| `contrast.json` | Raw `measure.py contrast` output. |
| `dominant.json` | Raw `measure.py colors --dominant` output. |
| `source.md` | The reproduction note. |

The reference is a **measurement subject**, not a template to copy. Its weak contrast and its bordered discrete control are recorded as `ask` rows against the relevant clauses, exactly as the protocol requires.

### Reproduce the numbers

Run from the skill root. Coordinates are `x,y,width,height` with the image's top-left as origin.

```bash
# Card background / description text / select control
python scripts/measure.py colors examples/reference-settings/reference.png \
  20,118,735,209 42,162,159,15 557,144,176,32

# Stroke heights for the title, group title, name and description
python scripts/measure.py text examples/reference-settings/reference.png \
  20,28,118,29 20,83,735,21 42,142,159,18 42,162,159,15

# Corner radii (reported as value +- error)
python scripts/measure.py radius examples/reference-settings/reference.png \
  20,118,735,209 557,144,176,32 637,349,118,32

# Contrast of the switch track against its knob
python scripts/measure.py contrast "#33c192" "#ffffff"
```

The committed JSON files were produced by these commands; rerunning them yields the same values. Pixel radius is read under an arc model, so continuous-curvature corners are underestimated by roughly half - see `../references/measure.md`.

### Validate the table

```bash
python scripts/lint_tables.py "examples/reference-settings/teardown-table.md"
# examples/reference-settings/teardown-table.md: scanned 9 rows, no violations
```

## `check-page/clean.html` - positive gate fixture

The smallest page that satisfies every machine-checkable rule, used to verify the page gate:

```bash
python scripts/check_page.py examples/check-page/clean.html
# violations: none   (exit 0)
```

It is a **test fixture, not a design template** - real design output still follows the full process in `SKILL.md`.

## `audit-report-min.md` - smallest passing audit product

The smallest report that carries every section and field `references/audit-report.md` requires, used to verify the audit gate:

```bash
python scripts/lint_tables.py examples/audit-report-min.md --audit
# examples/audit-report-min.md: scanned 30 rows, no violations   (exit 0)
```

Its content is illustrative filler, not a UI to imitate: what it demonstrates is the shape of the audit tables, the four-line declaration, the grade words, and one design-language update item.

## Why there is no bundled bad page

The skill deliberately ships **no complete counter-example page**. A concrete wrong implementation can be copied by the model by probability association. Wrong patterns are instead described as rules in `SKILL.md` and detected by `scripts/check_page.py`. To check a real deliverable, point the script at your own page:

```bash
python scripts/check_page.py path/to/your-page.html   # exit 0 = passes the gate
```
