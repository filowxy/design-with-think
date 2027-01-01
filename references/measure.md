# Measurement contract (scripts/measure.py)

This file covers only what each subcommand measures, how, its error range and when it fails. Usage philosophy and clauses live in SKILL.md.

Coordinates use the image's top-left as origin, in pixels. All output is JSON, and the `level` field reports the script's own source grade (1 = computed style, 2 = pixels measured by script); the grade word in a table follows SKILL.md 2.10.

| Subcommand | Measures | Method | Level | Error and failure conditions |
|---|---|---|---|---|
| `colors IMG x,y,w,h [...]` | Box background, the pixel farthest from it in luminance (text color), their contrast | Background = box pixel mode; text color = the pixel farthest from the background in luminance | 2 | A gradient or an image inside the box makes the mode meaningless; with two text colors in one box the farther one wins |
| `colors IMG --dominant N` | Whole-image colors and area share | Resized to 400 px wide, quantized to N colors | 2 | Shares come from the downscaled image, so use them for relative comparison only |
| `text IMG x,y,w,h [...]` | Stroke height, ink width, top/bottom/left/right bounds | Pixels differing from the background by more than `thr` count as ink; rows and columns are scanned | 2 | `thr` defaults to 0.08; two text colors in one box are unioned; this measures strokes, not font size |
| `radius IMG x,y,w,h [...]` | Corner radius | Fill = mode of the centre area; scan rows down from the top edge for the leftmost same-color pixel; median inset over the top three rows | 2 | An arc-model reading: continuous-curvature corners (squircle, superellipse) are underestimated by roughly half; fails when the element has a shadow or sits within `tol` of the background; meaningless when the box's top edge is not the element's edge |
| `contrast "#a" "#b" ...` | WCAG contrast plus AA/AAA/non-text verdicts | Relative luminance formula | 2 | None |
| `page URL [--selector s] [--vars] [--out dir]` | Computed-style summary, box coordinates, root variable table, screenshot | Chromium 1440x900, 1.5 s after load | 1 | Login walls, anti-bot pages and unloaded fonts skew the values; `--vars` reads `:root` rules from same-origin stylesheets only |

Font size is not reported by this script. Converting stroke height to a font size is a grade-three estimate and must be marked "estimated" in the table.
