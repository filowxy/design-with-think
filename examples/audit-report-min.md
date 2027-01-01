# Audit product - minimal positive fixture

This is a field example, not a UI to imitate. It only demonstrates the sections and wording `references/audit-report.md` requires; `--audit` uses it as the positive fixture.

## Audit declaration

```text
Design language: DESIGN.md read (2 terms, 1 update item)
Machine check: ran python scripts/check_page.py reports/sample.html, exit 0
Samples: reports/shots/settings-1040x760.png x1, 2027-01-01 10:20, 1040x760, dark, 1.0
Not measured: none
```

## Core sentence

Someone changing the settings of a note app wants to turn autosave off and set the interval to 5 minutes; this screen's position in the task = one step along the way | source = user stated

## Principles

| No. | Quotation |
|---|---|
| 1 | A setting gets one line of explanation; long text goes behind the info icon. |
| 2 | Focusing an input moves the caret only, no outer ring. |

## Walkthrough

| Step | Sees | Can do | Next cue |
|---|---|---|---|
| 1 | the editor group title and its three settings rows | scroll, read the group | the group title |
| 2 | the autosave switch with its current state on the right | click to toggle | the switch flips |
| 3 | the interval trigger showing "5 min" | open the menu and pick a value | the chevron |
| 4 | no message after a stray tap on the switch | tap again to change it back | the switch flips |

Check line: entry = step 1; decision points = step 2, step 3; completion = step 3; error recovery = step 4

## Reason-less elements

| Element | Rebuild attempt | Disposition |
|---|---|---|
| the explanation under the group title, "these settings only apply to the current workspace" | Tried: state the scope. The information points at no control, so the basis falls back to "general note" (0.10 hit) | delete |

## Decision list

| Element | Decision | Reason |
|---|---|---|
| Autosave switch | keep; value type=boolean, control=switch; one click toggles | keep it → so the user turns autosave off in one click → basis [core sentence "turn autosave off"; walkthrough step 2] |
| Interval trigger | change: value type=discrete, control=trigger; no border, the menu lists 1/5/10 minutes and marks the current one | change the trigger → so the user picks 5 minutes without memorizing the options → basis [core sentence "set the interval to 5 minutes"; walkthrough step 3] |

## Design language

Terms in use:

| Term | Where used | Defined in DESIGN.md |
|---|---|---|
| spacing scale | control row rhythm, walkthrough step 2 | yes |
| surface | the contrast pair in the coverage table | yes |

Deviations and update items:

| ID | Term or entry | What DESIGN.md says | What the code or artifact does | Change |
|---|---|---|---|---|
| U1 | autosave state | an on/off box | a switch at SettingsControls.tsx:88; the checked frame shows the thumb at the right end (measured) | modify |

## Pending items

| ID | Pending item | Options | Consequence of not deciding | Decider |
|---|---|---|---|---|
| P1 | Principle 2 conflicts with WCAG 2.2 SC 2.4.11: focusing an input moves the caret only | keep principle 2 and record the deviation / add a 1px ring | keyboard users cannot see which input has focus and edit the wrong field | product owner |

## Coverage

| Object | Conclusion | Grade | Evidence |
|---|---|---|---|
| Autosave switch | pass | measured | reports/shots/settings-1040x760.png box (612,180,36,20), thumb moves 16px after the click |
| Interval trigger | pass (source) | source | SettingsControls.tsx:88 has no border and no fill |
| Group title note | fail | source | SettingsPage.tsx:402 |

## Omissions

| Object | Why uncovered | How to re-measure |
|---|---|---|
| row counts differ: reason-less 1, decision list 2, coverage 3 | one row deleted, one kept and changed, one merged into the switch row | matched row by row in the decision list and in this section |

## State coverage

| Dimension | Conclusion | Evidence |
|---|---|---|
| Interaction states and transitions | covered | one frame before and one after hover; the switch transition runs 120ms |
| Narrowest usable width | covered | minimum window size read from shell/src/main.rs:578 (760x560) |
| Keyboard, screen reader, focus return | covered | focus returns to the trigger after the menu closes, SettingsControls.tsx:120 |
| Reduced motion | not applicable | the only motion is the 120ms switch displacement, switched off centrally in motion.ts:12 |
| Forced colors | not covered | none |
| IME and long localized copy | covered | the interval label relabels to 4 characters, 96px still free in the row |
| Loading, empty, error, disabled states | covered | one screenshot each for the empty and the disabled state |
| Destructive actions and undo | not applicable | this page has no delete or clear action |
| Performance and jank | not covered | none |
| Light/dark consistency | covered | one screenshot per theme, values in reports/contrast.json |
| Design-token drift | covered | no radius literal in the page, every radius uses --r-2 |
| Cross-skill rule conflicts | covered | see pending item P1 |

## Verification gaps

| Gap | Substitute evidence | Rerun command | Pass condition |
|---|---|---|---|
| Forced colors was never run | no forced-colors branch in the source; contrast.css:12 carries a prefers-contrast fallback | python scripts/lint_tables.py reports/sample.md --audit | exit 0 |
