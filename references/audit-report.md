# Audit deliverable format

Hangs off SKILL.md 1.9. Companion clauses: 0.30 (DESIGN.md as the living design language), 0.31 (evidence grade), 0.32 (pending item), 0.33 (design-language update item), 1.7 (two lines), 1.11 (machine-check degradation), 5.4 (reason-less element table), Section 6 (handoff).

## Where it lands and how it is checked

- Location: `<project>/reports/<object>-audit-<date>.md`; the same directory holds the raw script output (JSON) and the screenshots.
- Gate: `python scripts/lint_tables.py <report>.md --audit`, exit code 0 before the audit counts as delivered.
- The report is a work order, not prose: every section gives the fixer something to execute or to rule on. When there is nothing to write, write "none" or "not covered"; must not leave a cell blank and must not pad a section with filler.

## Required sections (fixed order; a missing one fails the audit)

| Section | Purpose | Hard requirement |
|---|---|---|
| Audit declaration | Records the design language, machine-check state and samples | The four lines below; labels must not change |
| Core sentence | 0.5 | Source tag at the end of the line |
| Principles | 0.6 | Verbatim quotations |
| Walkthrough | 0.7 | Check line after the table |
| Reason-less elements | 5.4 | Each row carries the rebuild attempt up to the 0.10 hit |
| Decision list | 0.12 | Every reviewed element has a decision and a reason |
| Design language | 0.30, 0.33 | Terms in use, deviations, and the update items they produce |
| Pending items | 0.32 | All five columns filled |
| Coverage | this file | Every row carries an evidence grade |
| Omissions | this file | Every "unverified" object in the coverage list appears here |
| State coverage | this file | One conclusion per dimension; blank counts as not written |
| Verification gaps | 1.11 | All four columns filled; the rerun command is executable |

## Audit declaration (four lines, fixed labels)

```text
Design language: DESIGN.md read (<n> terms, <n> update items) / absent (update item U<n>)
Machine check: ran <command>, exit <n> / degraded (see verification gaps)
Samples: <screenshot path> x<n>, <generated at>, <window size>, <theme>, <scale>
Not measured: <list> / none
```

- The design-language line names the file actually read and how many terms and update items came out of it. It must not carry a version anchor: `DESIGN.md@v3[D-01]` is the shape clause 0.30 forbids. A missing file is written "absent" plus the update item that records it.
- Every entry in "not measured" must have a matching row under verification gaps; if the two counts disagree the audit is not delivered.
- "Machine check" written as degraded must carry the unrun rule ids, the substitute evidence and the rerun command (1.11). "machine check not run" alone fails.

## Evidence grades (0.31)

| Grade | How it is obtained | May enter | Forbidden |
|---|---|---|---|
| measured | Readings taken at runtime in this task: screenshot plus script color or ruler reading, computed style, DOM box, recorded frame. Must record screenshot path, window size, theme, script name and raw-output file | Coverage, decision list, color and size tables | Passing off an old screenshot or a number from elsewhere; leaving out the sample parameters |
| source | Read from code, stylesheet, config or design file. Must give `file:line` or a selector | Every section | Writing what the source shows as a measurement |
| inferred | No reading from this task | Pending items, omissions, verification gaps only | Entering a "pass" conclusion; being written as fact |

When one claim has two sources of evidence, the grade column takes exactly one of the three (the stronger), and the weaker half goes into the evidence column: "SettingsControls.tsx:88 has no border; not measured". A compound grade word ("source-pass / not measured") violates 0.31. With source evidence only the conclusion reads "pass (source)".

## Design language (0.30, 0.33)

Two tables. This section records what the audit found about the project's design language; it does not reopen the design.

Terms in use — every term this audit leaned on, and whether DESIGN.md defines it:

| Term | Where used | Defined in DESIGN.md |
|---|---|---|
| spacing scale | 4.9 radius values; card and row padding | yes |
| surface | 4.17 neutral derivation; every contrast pair | missing (update item U1) |

- "Where used" names the clause, section or artifact the term appeared in, so a reader can check the usage without re-reading the audit.
- A term used but undefined must produce an update item; a term defined but never used in the product is not an audit finding, so leave it out.

Deviations and update items (0.33) — where the document and the implementation disagree:

| ID | Term or entry | What DESIGN.md says | What the code or artifact does | Change |
|---|---|---|---|---|
| U1 | surface | six roles listed, `surface` has no value | `--surface: hsl(225 6% 13%)` at tokens.css:14 (source) | add |
| U2 | corner form | "cards use continuous curvature" | all cards use `border-radius` only (source: card.css:31) | modify |

- The fourth column must carry a grade from 0.31 plus its location; an update item without evidence is a preference, not a finding.
- "Change" takes exactly one of add / modify / remove.
- Update items go to `document` per 6.3. They never block delivery, and they must not be closed by renaming the product's parts to match a stale document (0.30).
- must not write version anchors, `[D-n]` ids or "DESIGN.md is dead / out of date, ignore it" conclusions: the document is the shared vocabulary, not a baseline to certify against.

## Coverage

- Header: `Object | Conclusion | Grade | Evidence`. Three conclusions: pass / fail / unverified.

## Omissions

- Header: `Object | Why uncovered | How to re-measure`. The re-measure cell must be an executable action; "watch it later" is not one.
- Reconciliation: the reason-less element table, the decision list and the coverage list differ in row count — the omissions table must explain where the difference went (deleted, merged into a sibling, moved outside the audited entry range). An unexplained difference fails the audit.

## Pending items

Header: `ID | Pending item | Options | Consequence of not deciding | Decider`.

- The consequence column states what the user runs into; "affects polish" or "risky" are not consequences.
- When no consequence can be written, it is not a pending item: decide it on the spot and keep it out of the table.
- A conflict that touches Section 6.5 must name both sides' clause numbers or rule names.
- Pending items must not be mixed into settled rows, and a fix offered in the body while a pending item is still open violates 0.32.

## State coverage (minimum set)

| Dimension | Conclusion | Evidence |
|---|---|---|
| Interaction states and transitions (hover, press, drag, selection, mid-transition frames) | covered / not covered / not applicable | |
| Narrowest usable width (value taken from the minimum window size or breakpoint in the code; must not invent a number) | | |
| Keyboard, screen reader, focus return (tab order, focus trap, focus after close) | | |
| Reduced motion (`prefers-reduced-motion`) | | |
| Forced colors (`forced-colors` / high-contrast themes) | | |
| IME and long localized copy (Enter during composition, text that grows after localization) | | |
| Loading, empty, error, disabled states | | |
| Destructive actions (close, delete, clear) and the undo path | | |
| Performance and jank (long lists, streaming output, animation cost) | | |
| Light/dark consistency (readings taken in both themes for the same element) | | |
| Design-token drift (literals beside tokens, stacked stylesheets overriding each other) | | |
| Cross-skill rule conflicts (mutual exclusions between this skill, the audit skill and accessibility floors) | | |

- "Not applicable" must carry a reason (for example, a static page with no motion); a blank counts as not written.
- Every conclusion must match the rest of the report; a conclusion with no evidence counts as not covered and goes into omissions.

## Verification gaps and rerun (1.11)

Header: `Gap | Substitute evidence | Rerun command | Pass condition`.

- The rerun command must be one actually run in this task, or one that runs from the repository root as written; "add a self-check" is not a rerun command.
- The pass condition is an exit code or an assertion, not "looks right".
