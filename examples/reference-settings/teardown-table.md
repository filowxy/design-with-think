# Reference settings page - teardown table

Reference = examples/reference-settings/reference.png (775x922, dark-theme settings page, bundled with this example; open reference.html in a browser to reproduce). Measurement script = scripts/measure.py; the raw output sits in the same directory as JSON. One element per row; disposition takes one of three values: adopt / do not use / ask.

| Element | Role | Structure or control form | Measurements | Behavior | Disposition |
|---|---|---|---|---|---|
| Page title | page title (0.24) | single line, no note line under it | box (20,28,118,29) measured; stroke height 24 measured, font size about 25 estimated; #e8e8ea on background 14.52:1 measured (measure.py contrast) | none | adopt: the title reports the name only |
| Gear icon button | control (action) | icon button, no border | box (727,29,28,28) computed (page opened, box read); background #2a2b2e estimated | unknown | ask: an icon button carries no text, so 4.4's action naming depends on the aria-label, which a screenshot cannot show |
| Basic settings | group title | text above the card, no note line | box (20,83,735,21) measured; stroke height 18 measured, font size about 19 estimated; #e8e8ea on background 14.52:1 measured | none | adopt: satisfies 4.13 and 4.14 |
| First card | container-class element | rounded panel holding rows | box (20,118,735,209) measured; surface #202124 hsl(225 6% 13%) against background 1.1:1 measured; radius 5 ± 3 measured | none | adopt the panel structure; the radius against the 0.19 scale is in the "ask" row below |
| Theme (name) | name | bold text at the start of the row | box (42,142,159,18) measured; stroke height 12 measured, font size about 14 estimated; #d1d3db on surface 10.77:1 measured | none | adopt: the name-plus-description row structure |
| Theme (description) | body | one sentence under the name | box (42,162,159,15) measured; stroke height 10 measured, font size about 13 estimated; #666b75 hsl(220 7% 43%) on surface 3.0:1 measured | none | ask: below the 4.5:1 floor of 4.20, and below WCAG 2.2 AA |
| Theme select | control (discrete) | bordered select box, value text plus chevron inside | box (557,144,176,32) measured; fill #26272b hsl(228 6% 16%), text on surface 9.98:1 measured; radius 3 ± 3 measured; border 1px estimated | unknown | ask: the border conflicts with 0.26 ("a trigger must not have a border"), and the radius disagrees with the 0.18 inverse formula |
| Switch | control (boolean) | pill switch, white knob | track #33c192 hsl(160 58% 48%) and knob #ffffff measured, contrast 2.29:1 measured (contrast.json); box not measured | unknown | adopt the form; the knob's miss of the 3:1 floor against the track is recorded as its failure |
| Go to settings | control (action) | filled button | box (637,349,118,32) measured; fill #292b2e, text #d1d3db 9.5:1 measured; radius 4 ± 3 measured | unknown | adopt: fill is used on actions only, which matches 0.26 |

Ask: the Theme (description) and Theme select rows (4.20; 0.26, 0.18). Unmeasured: the switch box; the select border width (estimated). Rejected assumptions: none. To recheck: the gear icon button's background (estimated). Clauses checked: 0.26, 4.6 to 4.21.
