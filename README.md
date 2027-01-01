<div align="center">

# design-with-think

### Think the task and the user flow through first. Give every design decision a reason that survives review — then write the interface.

[![CI](https://github.com/filowxy/design-with-think/actions/workflows/ci.yml/badge.svg)](https://github.com/filowxy/design-with-think/actions/workflows/ci.yml)
[![License: Apache-2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-0.3.0-informational.svg)](CHANGELOG.md)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-3776AB?logo=python&logoColor=white)](requirements.txt)
[![GitHub stars](https://img.shields.io/github/stars/filowxy/design-with-think?style=flat)](https://github.com/filowxy/design-with-think/stargazers)

An [Agent Skill](https://agentskills.io) for coding agents. It turns "make me a page" into a short, checkable chain: **understand the user's task → walk the flow as that user → give every decision a traceable reason → measure any reference → build → verify**. Works with Claude Code, OpenCode, Codex, and any harness that loads a `SKILL.md`.

[Install](#install) · [Quickstart](#quickstart) · [How it works](#how-it-works) · [See it work](#see-it-work) · [Scripts](#scripts) · [Documentation](#documentation) · [Credits](#credits)

</div>

> **Language note.** The contract is English-only: `SKILL.md`, `references/`, `examples/` and the scripts share one vocabulary, and the scripts parse the English table headers.

---

## Why

Agents produce interfaces that *look* finished while deciding nothing. Every spacing, color, and control exists without a why. Review turns into a taste argument. Changes turn into rerolls. A reference screenshot gets copied by vibe.

**design-with-think** makes the why mandatory and checkable:

- **The walkthrough comes before pixels.** The agent walks the design from entry to task completion, one line per step — what the user sees, what they can do, what tells them where to go next — covering entry, every decision point, completion, and the way back after a mistake.
- **Every decision keeps its receipt.** Each element gets a one-line reason that points at the core sentence, a verbatim principle, or a walkthrough step. "Common practice", "best practice", and "mainstream products do this" are rejected as no-reason by rule.
- **References are measured, not admired.** Given a screenshot, the skill tears it down one row per element, with box coordinates and measured color / stroke / radius / contrast values. Every value carries an evidence grade — computed, measured, or estimated — and estimates may never impersonate measurements.
- **Adoption is a closed loop.** Anything adopted from a reference must land in the decision list tagged with that reference, then be re-measured on your own render. "Adopted" but not implemented is judged invalid.
- **Design state lives in files.** `DESIGN.md` is the project's living design language — how its parts are named and which values those names resolve to; it is refreshed through impeccable's `document` command rather than treated as a benchmark. The task-scoped artifacts (walkthrough, teardown, decision list, adaptation, alternate track) live under `reports/`, and the chat stays short.
- **A deterministic gate backs the prose.** Three scripts measure references, lint the required tables, and machine-check the rendered page. A page deliverable is not done until the checker exits `0`.

### What changes in the workflow

| | A typical agent run | With design-with-think |
|---|---|---|
| Starting point | "Build a settings page" → code | A core sentence: who, in what scenario, completing what task, plus its source |
| Before layout | Familiar patterns | A step-by-step user walkthrough with a completeness check line |
| A color / radius / spacing | Chosen by feel | A value, the two things it distinguishes, and a scale token or derivation |
| "Best practice says…" | Accepted as justification | Rejected as a statistical-basis non-reason (clause 0.10) |
| Reference screenshot | Eyeballed and copied | Box coordinates, measured values, evidence grade, per-row adopt / no / ask |
| A borrowed idea | Maybe appears | Adopt → decision row → re-measure your own render |
| Design review | Taste opinions | Rebuild a reason for every element; reason-less elements get delete / redesign / ask |
| Where decisions live | Scattered in chat | `reports/` (task artifacts) + the project's `DESIGN.md` (design language) |
| Definition of done | It renders | `check_page.py` exits `0` |

## How it works

The request is routed to one of four task types (clause 0.14), taken in priority order:

| Request shape | Task type | Path |
|---|---|---|
| "Review / audit / find problems in this UI" | **Review** | Rebuild reasons first (line A), then run machine checks (line B) — the two never mix |
| Only a number, word or color changes | **Touch-up** | Record the user instruction; add one reason line for non-instruction tweaks |
| Existing page/code plus a structural change | **Redesign** | Full process; the walkthrough starts at the current interface's entry |
| Everything else | **New design** | Full process, sections 2 → 3 → 4 → 5 |

```mermaid
flowchart TD
  A["Your request"] --> B{"Task type (0.14)"}
  B -->|"new / redesign"| C["1 Establish: core sentence, principles, walkthrough"]
  B -->|"review"| R["Line A: rebuild a reason for every element"]
  B -->|"touch-up"| T["User instruction plus one reason line"]
  C --> D{"Reference screenshot?"}
  D -->|"yes"| E["2.5 Measure and teardown, graded evidence"]
  D -->|"no"| F["3 Decide: one traceable reason per element"]
  E --> F
  F --> G["4 Derive: hierarchy, controls, color, corners, adaptation, alternate track"]
  G --> H["5 Output: DESIGN.md + reports/ + short chat"]
  H --> I{"check_page.py exit 0?"}
  I -->|"no"| G
  I -->|"yes"| J["Deliver the artifact"]
  R --> K["Line B: check_page.py plus lint_tables.py"]
  K --> L["Review table in reports/"]
```

### The contract at a glance

| Section | Produces |
|---|---|
| 0 Definitions | The shared vocabulary: core sentence, principles, walkthrough, reason, evidence grades, pending items, design-language update items, corner/concentric formulas, control semantics, color roles |
| 1 General rules | Clause ordering, independent review lines, machine-check degradation, reading `DESIGN.md` without treating it as a ruler, the audit deliverable gate, output discipline |
| 2 Establish | Core sentence (0.5), verbatim principles table (0.6), walkthrough + check line (0.7) |
| 2.5 Reference teardown | Six-column measured table, three evidence grades, box coordinates, dispositions, the borrowing loop |
| 3 Decide | One reason per element; banned-basis hit → rewrite once → delete |
| 4 Derive | Hierarchy, feedback, motion, copy, corners and concentric radii, control/value binding, neutral-color derivation, lightness table, contrast floors, type scale, adaptation, alternate track |
| 5 Output | Task artifacts under `reports/`, design language in `DESIGN.md`, a minimal chat reply; the page gate |
| 6 Handoff | Ownership split with audit-type skills (`impeccable`), the three document commands (`init`, `extract`, `document`) with triggers, inputs and outputs, call order, handover artifacts, and a precedence ladder where product facts beat any document |

### Where output goes

- **`<project>/DESIGN.md`** — the project's living design language: the term table (term, definition, where it applies), the value sets those terms resolve to (spacing, type, the six color roles per theme in HSL), and `Map:` lines pointing at files where values really live. It is a language, not a yardstick: the skill reads it for names and values, records deviations as update items, and hands it to `document` to be rewritten. No version anchors, no `[D-n]` ids, no line-number citations; it keeps whatever canonical format the project (or impeccable) already writes.
- **`<project>/reports/`** — task artifacts: walkthrough and check line, teardown table, side-by-side measurement comparison, decision list, adaptation decisions, alternate track, review table, the audit report, and raw script JSON.
- **The chat** — only the core sentence, the check line, a one-line-per-item change summary, the artifact, and at most one confirmation question. Process tables are never pasted into the conversation.

## Install

### 1. Install the skill

**With the skills CLI** (works directly from GitHub, no indexing wait):

```bash
npx skills add filowxy/design-with-think --skill design-with-think
```

**Or copy manually.** This repository's root *is* the skill folder (`SKILL.md` sits at the root):

```bash
git clone https://github.com/filowxy/design-with-think.git

# Claude Code — global
cp -r design-with-think ~/.claude/skills/design-with-think

# OpenCode — global (OpenCode also reads ~/.claude/skills and ~/.agents/skills)
mkdir -p ~/.config/opencode/skills
cp -r design-with-think ~/.config/opencode/skills/design-with-think
```

Project-local installs use `.claude/skills/`, `.opencode/skills/`, or `.agents/skills/` inside your project. On Windows PowerShell, replace `cp -r src dst` with `Copy-Item -Recurse src dst` and `~` with `$env:USERPROFILE`.

| Harness | Project skills folder | Global skills folder |
|---|---|---|
| Claude Code | `.claude/skills/` | `~/.claude/skills/` |
| OpenCode | `.opencode/skills/` (also `.claude/skills`, `.agents/skills`) | `~/.config/opencode/skills/` (also `~/.claude/skills`, `~/.agents/skills`) |
| Agentskills-compatible / Codex-style | `.agents/skills/` | `~/.agents/skills/` |

### 2. Install the script dependencies

```bash
cd design-with-think
python -m pip install -r requirements.txt
python -m playwright install chromium
```

- `lint_tables.py` needs **nothing but the Python standard library**.
- `measure.py colors|text|radius` needs **Pillow**.
- `measure.py page` and `check_page.py` need **Playwright + Chromium**.

If the bundled Chromium download is blocked on your network, point the scripts at an installed browser:

```bash
export PW_CHANNEL=chrome      # or: msedge
# Windows PowerShell:  $env:PW_CHANNEL = "chrome"
# or set PW_EXECUTABLE=/full/path/to/browser
```

### 3. Verify the install

```bash
# The bundled teardown table lints clean:
python scripts/lint_tables.py "examples/reference-settings/teardown-table.md"
# → ...: scanned 9 rows, no violations   (exit 0)

# The bundled audit product passes the audit gate:
python scripts/lint_tables.py examples/audit-report-min.md --audit
# → ...: scanned 30 rows, no violations   (exit 0)

# Measurement math works:
python scripts/measure.py contrast "#33c192" "#ffffff"
# → {"level": 2, "pairs": [{"contrast": 2.29, ...}]}

# The page gate runs against the positive fixture (exit 0):
python scripts/check_page.py examples/check-page/clean.html
# → violations: none

# On a real deliverable, point it at your page instead:
python scripts/check_page.py path/to/your-page.html
```

Use `python` instead of `python3` on Windows.

## Quickstart

There are no special commands to memorize — the skill activates on design and review requests. Talk to it as you normally would:

- **New design:** *"Design a settings page for a Markdown note app. Users need to change theme, editor font size, and sync settings."*
- **With a reference:** attach a screenshot and say *"Borrow the density and grouping from this."*
- **Review:** *"Review this dashboard"* (with its code, URL, or screenshot).
- **Redesign:** *"Redesign this checkout flow"* (point it at the existing files).
- **Touch-up:** *"Make the primary button 44 px tall."*

Before any code, the agent produces the core sentence, the principles table (or "no principles"), and the walkthrough with its check line — then the decision list. A format illustration (the real run writes complete tables, not abbreviations):

```text
Core sentence:
A freelance writer exporting a finished article to PDF late at night; this screen's
position in the task = wrap-up | source = user stated

Walkthrough row:
4 | Sees: the Export button and format menu | Can: pick PDF/Markdown, export |
  Next cue: the enabled Export button once a title exists

Reason:
D: keep Export in the top bar → so the writer finishes without opening a menu
→ basis: walkthrough step 4 (wrap-up)
```

Rows marked **ask** wait for your ruling, and self-set numeric values in `references/sources.md` wait for your approval. You keep the taste decisions; the skill keeps the receipts.

## See it work

[`examples/reference-settings/`](examples/reference-settings/) is a real, reproducible teardown. The reference page and its 775×922 screenshot are bundled, along with every raw JSON measurement.

![Bundled reference settings page: a dark settings screen with a title, one grouped card of theme/toggle rows, and an action button](examples/reference-settings/reference.png)

### 1. Measure — never admire

```bash
python scripts/measure.py colors examples/reference-settings/reference.png \
  20,118,735,209 42,162,159,15 557,144,176,32
```

The relevant `boxes` portion of the JSON output:

```json
{
  "boxes": [
    { "box": [20, 118, 735, 209], "bg": "#202124", "bg_hsl": "hsl(225 6% 13%)", "fg": "#ffffff", "contrast": 16.1 },
    { "box": [42, 162, 159, 15],  "bg": "#202124", "fg": "#666b75", "contrast": 3.01 },
    { "box": [557, 144, 176, 32], "bg": "#26272b", "fg": "#d1d3db", "contrast": 9.98 }
  ]
}
```

Stroke heights and corner radii are measured the same way (`measure.py text`, `measure.py radius`); the card radius reads `5 ± 3 px`. Every value in the teardown carries a grade — **computed** (read from computed styles), **measured** (pixels via script), or **estimated** (eyeballed only when no script exists) — and estimated rows go onto a recheck list.

### 2. Adjudicate — adopt, do not use, or ask

An excerpt of the full table in [`examples/reference-settings/teardown-table.md`](examples/reference-settings/teardown-table.md):

| Element | Measured fact (grade) | Disposition |
|---|---|---|
| Settings card | `#202124` surface, radius `5 ± 3 px` (measured) | **Adopt** the grouped-card structure; reconcile radius with the scale |
| Theme description | `#666b75` on `#202124` = `3.01:1` (measured) | **Ask** — below the `4.5:1` floor (clause 4.20) |
| Theme select | Bordered value+chevron trigger (measured) | **Ask** — conflicts with clause 0.26: a discrete-control trigger has no border or fill |
| Switch | Track `#33c192` vs white knob = `2.29:1` (measured) | **Adopt** the form; record the contrast miss |

A reference is an object to measure, never a basis by itself. "The reference does it this way" is explicitly a banned justification (clause 0.10).

### 3. Validate the table

```bash
python scripts/lint_tables.py "examples/reference-settings/teardown-table.md"
# examples/reference-settings/teardown-table.md: scanned 9 rows, no violations
```

The raw JSON files are committed next to the table, so anyone can rerun the commands with the recorded box coordinates and get the same values.

> **No counter-example page is shipped, on purpose.** A complete "bad page" is a copyable artifact the model might reproduce by probability association. Wrong patterns are described as rules and detected by the checker instead.

## Scripts

| Script | Dependencies | Purpose | Exit codes |
|---|---|---|---|
| `scripts/measure.py` | Pillow; Playwright for `page` | Color/contrast, stroke height, radius, dominant colors, computed-style capture | JSON on stdout |
| `scripts/lint_tables.py` | stdlib only | Column counts, banned taste/statistical words, evidence grades, control binding, empty reasons, borrowing-loop closure; `--audit` adds the audit sections, declaration, pending-item consequences and rerun commands | `0` clean · `1` violations |
| `scripts/check_page.py` | Playwright + Chromium | Machine-checkable clauses against a rendered page/DOM | `0` pass · `1` violations · `2` page failed to load |

### `measure.py` subcommands

| Subcommand | Measures | Grade |
|---|---|---|
| `colors IMG x,y,w,h …` | Box background (mode), farthest-luminance text color, contrast | measured (2) |
| `colors IMG --dominant N` | Whole-image dominant colors with area share | measured (2) |
| `text IMG x,y,w,h …` | Stroke height, ink width and bounds via row/column scan | measured (2) |
| `radius IMG x,y,w,h …` | Corner radius under an arc model, with error band | measured (2) |
| `contrast "#a" "#b" …` | WCAG contrast plus AA / AAA / non-text verdicts | formula (script level 2) |
| `page URL` | Computed-style summary, boxes, root variables, screenshot | computed (1) |

Pixel radius is an arc-model reading: continuous-curvature (squircle) corners are underestimated by roughly half, and the value is meaningless when the box's top edge is not the element's edge. Full error and failure conditions live in [`references/measure.md`](references/measure.md).

### What `check_page.py` enforces

Only the machine-checkable subset is automated; the rest of the contract is agent-enforced. Violations affect the exit code; **report** items are advisory.

| Rule | Checks | Kind |
|---|---|---|
| C1 | Text contrast below `4.5:1` (the `7:1` body target is only counted — the script cannot tell body from secondary text) | violation |
| C2 | Border / non-text contrast below `3:1` | report |
| C3 | Heading size order `h1 > h2 > h3` | violation |
| C4 | A short note paragraph directly under `h1`/`h2` (clause 4.14) | report |
| C5 | Description repeats its name, or repeats the value already shown by the control | violation |
| C6 | Control/value-type binding: border/fill only on actions; menu triggers borderless; switches carry no popup | violation |
| C7 | Concentric nested radii `r ≈ max(0, R − padding)` within `2 px` | report |
| C8 | Right edges of controls in one row aligned within `1 px` | report |
| C9 | Rejected surface patterns: gradient text, one-sided color bar, zero-offset colored glow, emoji used as an icon | violation |

Usage and the rule-to-clause mapping are documented in the header docstring of `scripts/check_page.py` and in [`references/output-tables.md`](references/output-tables.md). (`measure.py` is argparse-based and supports `--help`; `check_page.py` takes the page path as its first argument.)

## Documentation

| Path | Contents |
|---|---|
| [`SKILL.md`](SKILL.md) | The process contract, clauses 0-6, in the same vocabulary the scripts parse |
| [`references/measure.md`](references/measure.md) | What each measurement command does, its error range and failure conditions |
| [`references/output-tables.md`](references/output-tables.md) | Fixed table headers, format words, and lint rules |
| [`references/audit-report.md`](references/audit-report.md) | The audit deliverable: required sections, four-line declaration, evidence grades, the design-language register and update items, the audit tables, the 12-dimension state-coverage minimum set, rerun method |
| [`references/sources.md`](references/sources.md) | Provenance of every numeric clause; rows marked *self-set* await the maintainer's ruling |
| [`references/learned.md`](references/learned.md) | Practices learned from references/reviews, each with source, scope and confidence |
| [`examples/reference-settings/`](examples/reference-settings/) | One real, reproducible teardown with raw measurements |
| [`examples/audit-report-min.md`](examples/audit-report-min.md) | The smallest passing audit product, the fixture for `--audit` |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | How to change a clause without breaking the cross-references |
| [`CHANGELOG.md`](CHANGELOG.md) | Release history |

The skill reads these files **on demand** — with a reference it reads `measure.md`; when writing tables, `output-tables.md`; when a number's origin is questioned, the matching row of `sources.md`. It never reads the whole bundle up front.

## Customizing and governance

- **`DESIGN.md` is a language, not a ruler.** The skill reads it for terms and values, records deviations as update items, and asks impeccable's `document` to rewrite it; it never starts a second design file, never cites a version anchor, and never rejects a decision because the document does not mention it.
- **Self-set numbers are honest.** Values without a standards source are marked *self-set* in `references/sources.md` and wait for your decision — the skill does not disguise invented numbers as specifications.
- **Learned practices are not clauses.** Anything learned from a teardown or review goes into `references/learned.md` with source, scope and confidence (`measured` / `verified` / `speculative`). Speculative entries cannot serve as a basis, and nothing is promoted into `SKILL.md` unless you explicitly promote it.
- **Changing a clause is a synchronized change.** Clause numbers are referenced by the scripts, the references and the examples. Follow [`CONTRIBUTING.md`](CONTRIBUTING.md).

## Limitations

- Table linting keys off the English headers and grade words; a renamed header silently disables its rules, so copy headers verbatim.
- `check_page.py` and `measure.py page` need a browser. Without one, a review may not rest on a single line saying "machine check not run": it must name the unrun rules, give substitute evidence, and give a rerun command with a pass condition (clauses 1.7, 1.11).
- Pixel measurements have real error bands (for example radius `±3 px`, squircle underestimation); the skill requires those bands and grades to be written down.
- Many clauses — walkthrough quality, reason traceability, the alternate track, adaptation reasoning — are enforced by the agent, not by the checker. The scripts are a floor, not the whole contract.
- This is a **process and evidence protocol**, not a component library or a visual style kit. It works with whatever stack and visual direction your project already has.

## Relationship to other skills

This skill stands on research into other strong agent-skill repositories; only individual mechanisms were adapted, and the process contract (walkthrough, reason tracing, graded teardown, the borrowing loop, the `DESIGN.md`/`reports/` split) is original.

- **[impeccable](https://github.com/pbakaus/impeccable)** by Paul Bakaus — the machine-checkable subset of its refuse list (enforced as C9), the two-independent-lines review design (clause 1.7), and the copy principle that controls name their action. Section 6 is the explicit handoff contract with it: impeccable owns review and polish plus the three document commands — `init` (PRODUCT.md), `extract` (tokens and components), `document` (DESIGN.md) — with one trigger, input and output each; the section also fixes the call order, the artifacts that cross over, and a precedence ladder in which product facts beat any document. See [`NOTICE`](NOTICE).
- **[anydesign](https://github.com/uxKero/anydesign)** — evidence-first extraction with explicit confidence markers and "insufficient information" over invented tokens.
- **[UI Skill Lab](https://github.com/Jason904/ui-skill-lab)** — source-strictness rules, rejected-assumptions lists, and bounding-box evidence for visual claims.
- **[REA](https://github.com/morluto/rea)** — reporting evidence together with the limits of what was examined.
- **Standards and craft references** — WCAG 2.2 contrast formulas, Apple Human Interface Guidelines, Material 3 color/control semantics, and *Refactoring UI* for functional color. Full provenance per numeric clause is in [`references/sources.md`](references/sources.md).

## Contributing

Issues and pull requests are welcome. Because clause numbers are cross-referenced by two language editions, three scripts and the reference docs, please read [`CONTRIBUTING.md`](CONTRIBUTING.md) before editing `SKILL.md`. Run the local checks listed there. By contributing you agree your work is licensed under Apache-2.0.

## License

[Apache License 2.0](LICENSE). See also [`NOTICE`](NOTICE) for attribution of adapted ideas.
