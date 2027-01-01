# Table formats

Every table in this file is parsed by `scripts/lint_tables.py`. Header words are fixed; a table whose headers drift is not recognized and its rules silently stop applying, so copy the headers verbatim.

## Teardown table (SKILL.md 2.6)

Fixed six headers: `element | role | structure or control form | measurements | behavior | disposition`.

- Each value in the measurements cell carries a grade word: `computed` / `measured` / `estimated` / `unmeasured` / `insufficient` (2.10).
- A visibility claim writes `box (x,y,width,height)` inside the measurements cell (2.11).
- The disposition cell takes exactly one of `adopt` / `do not use` / `ask`.
- Three fixed paragraphs follow the table: `ask` (with clause numbers), `unmeasured`, `rejected assumptions`.

## Decision list (SKILL.md 0.12, 4.16)

Headers: `element | decision | reason`.

- An element with a value or a trigger writes `value type=[boolean/discrete/continuous/action], control=[switch/menu/trigger/slider/button]` in the decision cell; the two words appear together or not at all.
- The reason cell cites only the core sentence, principles, walkthrough steps or clause numbers.
- A row adopted from a reference carries the tag `reference=[reference name]` (2.16).

## Adaptation decisions (SKILL.md 0.23)

Headers: `container | container change | size class change | state change | reason`; the three middle cells use the format words of 0.23.

## Borrowing comparison (SKILL.md 2.16)

Headers: `element | reference value | our value | delta | grade`; one row per measured property, so a disagreement is visible without prose.

## Audit tables (SKILL.md 1.9, `references/audit-report.md`)

| Table | Headers |
|---|---|
| Design-language terms (0.30) | `term | where used | defined in DESIGN.md` |
| Update items (0.33) | `id | term or entry | what DESIGN.md says | what the code or artifact does | change` |
| Pending items (0.32) | `id | pending item | options | consequence of not deciding | decider` |
| Coverage | `object | conclusion | grade | evidence`; conclusions = pass / fail / unverified |
| Omissions | `object | why uncovered | how to re-measure` |
| State coverage | `dimension | conclusion | evidence`; conclusions = covered / not covered / not applicable |
| Verification gaps (1.11) | `gap | substitute evidence | rerun command | pass condition` |

Fixed vocabularies:

- Evidence grade: `measured` / `source` / `inferred` (0.31). A `pass` row must not carry `inferred`.
- Update-item change: `add` / `modify` / `remove`; the evidence cell carries a grade and a location (0.33).
- The consequence cell of a pending item must not be blank; the rerun command must not be a "suggested" placeholder.
- No version anchors or `[D-n]` ids anywhere: DESIGN.md is cited by term name (0.30).

## Validation

`python3 scripts/lint_tables.py FILE.md` checks column counts, taste words, statistical bases, grade words, value-type/control binding, empty reasons and off-table control forms. A nonzero exit means violations.

`python3 scripts/lint_tables.py AUDIT.md --audit` adds the audit product's required sections, the four audit table headers, the four declaration lines, pending-item consequences, evidence grades, the design-language register, update-item verbs and rerun commands (R9 to R15).
