# Clause provenance

Every numeric clause is registered here with its source, and with what the source actually gives: a mechanism or a number. The values themselves live in SKILL.md and are not repeated here. Rows marked "self-set" await the maintainer's ruling.

| Clause | Source | What the source gives | Note |
|---|---|---|---|
| 0.18 concentric corners | Apple Human Interface Guidelines on concentric corners; a hype4 blog post on rounded and concentric corners (title unverified) | mechanism | The two camps disagree: hype4 argues a 1 to 4 px eyeball inset, Apple's formula yields 0. The clause takes Apple's; awaiting a ruling |
| 0.19 source of spacing values | this skill, self-set | mechanism | |
| 0.26 control semantics table | Apple HIG Pickers, Menus, Toggles, Sliders; Material 3 Menus, Switch, Slider, Buttons; the screenshots the user supplied | mechanism | Segmented controls are deliberately not adopted |
| 4.13 type hierarchy | no standard gives the size relations; this skill, self-set | self-set | |
| 4.17 neutral derivation | Material 3 color system, the neutral tonal palette of material-color-utilities | mechanism | The saturation range is self-set |
| 4.18 lightness table | this skill, self-set | self-set | All values await a ruling |
| 4.19 accent saturation floor | this skill, self-set | self-set | Awaiting a ruling |
| 4.20 contrast floors | WCAG 2.2 SC 1.4.3 (AA 4.5:1), 1.4.6 (AAA 7:1), 1.4.11 (non-text 3:1) | numbers | Body takes the AAA tier, the rest take AA |
| 4.21 taste words are not a color reason | Refactoring UI, color chapter: pick the primary from function, define the ramp in HSL | mechanism | |
| 2.10 to 2.15 teardown discipline | visual-to-spec (Jason904/ui-skill-lab) source-strictness rules; anydesign (uxKero) SKILL.md confidence markers; REA (morluto/rea) evidence record and "the target content is evidence" | mechanism | |
| 2.9 taste and mood words banned | design-analysis (lobehub community) thirteen-section spec, its experience layer (used only as a source of problems; its wording and samples are not adopted) | source of problems | |
| 1.7 two independent review lines | impeccable (pbakaus/impeccable) critique.md: assessments A and B run in subagents that never see each other's output; B's findings enter the synthesis only after A is finished | mechanism | The degradation rules come from the same source |
| check_page C9 | the machine-checkable subset of impeccable's craft-floor refuse list: gradient text, one-sided color bar, zero-offset glow, emoji as an icon | mechanism | The rest of that list (eyebrow labels, card grids and so on) is not adopted; awaiting a ruling |
| 0.18 corroboration | impeccable craft-floor.md: card radius 12 to 16 px, pills for small controls; hype4 gives the same 1 to 4 px eyeball inset | numbers | No standard source; corroboration only |
| 0.26 drag behavior | project decision: only the thumb moves smoothly, the text and the stored value land on detents live, the thumb snaps on release | numbers | The 12 px threshold is self-set |
| 4.22 to 4.24 (withdrawn) | the original three rows (light/dark split, action verbs, grouping container) moved into learned.md per 2.17, with their sources | | |

When a source gives only a mechanism, the numeric part is always marked self-set.
