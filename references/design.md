# Design

Values live in `scripts/figkit/tokens.py`; if this page disagrees, tokens win.

## Colour: meaning only
| Role | Use | Constructor |
|---|---|---|
| Subject (ours, intervention, AI) | indigo `#4F46C5`, bold name | `T.ours` |
| Variant or ablation of subject | indigo tint, dashed | `T.ours_variant` |
| Comparators (max 3) | warm greys; square, diamond, triangle | `T.comparator(name, i)` |
| Classes without a subject (max 5) | blue, brick, light green, purple, ochre | `T.category(name, i)` |
| Drawn mistakes (false positives) beside found ones | brick `#B8432F`, set apart by side and count | `T.FALSE` |
| Magnitude | warm grey ramp | `color.SEQUENTIAL` |
| Signed around zero | indigo to amber | `color.DIVERGING` |
| On greyscale images | reference amber, ours violet, others cyan/white dashed | `T.OVERLAY` |

No rainbow or jet. No red-versus-green. Hue never alone: add marker, dash or text.

## Type (pt at print size, nothing else)
| Size | Use |
|---|---|
| 8 bold | panel letter |
| 7 | panel heading, axis label |
| 6.5 | ticks, categories, legend, value and direct labels |
| 6 | n =, intervals, colour-bar ticks, scale bar |

Nimbus Sans (Helvetica shapes). Sentence case. Bold only for panel letters and the subject. Units in parentheses: `Volume (mL)`. True minus. Same decimals within a quantity: DSC `0.79` or `79.2` (%), pick one per paper.

## Page and columns
| Width | mm (default) | Panel columns |
|---|---|---|
| `single` | 89 | 1, or 2 small |
| `onehalf` | 136 | 2–3 |
| `double` | 183 | 3–4; image grids up to 6 |

Max height 170 mm. Place with `layout.columns` + `layout.panel`; same `head` for all panels of a row.

## Size: no bigger than needed
Authors fight page limits. Space is earned by information, not importance.

| Content | Width |
|---|---|
| one simple panel: bars up to about 3 series × 3 groups, one curve or point plot, a short forest | `single` |
| two simple panels | `single` stacked, or `onehalf` if the venue has it |
| dense or fine-grained: several factors, many categories or rows with value columns, 3+ panels read together, image grids | `onehalf` or `double` |

- Try the narrowest width first. Widen only when the audit fails or detail the claim needs gets lost.
- Height follows content: rows × pitch; plots at the low end of their range. No empty bands, no stretching to fill a column.
- Save space by removing: panels that do not serve the claim (supplement), repeated axis labels and legends (share them), a panel that restates another.
- A handful of numbers is a sentence or a table, not a figure.
- Never by smaller fonts, thinner lines, tighter rhythm or scaling.
- Gallery figures are multi-panel demos at `double`: copy the block, not the width.
- Wider than `single`? Tell the user why.

## Rhythm (mm)
| Gap | mm |
|---|---|
| ink to page edge | 2 |
| between panel columns / rows | 4 / 5 |
| letter to heading | 1.4 |
| heading line to line | 3 |
| last head line to plot | 2.4 |
| y-axis zone | 8 (`label_w` for category names) |
| mark to its label | 1 |
| side-by-side texts, minimum | 0.6 |
| vertical bar / gap in group / between groups | 5.2 / 1.4 / ≥2.4 |
| horizontal bar / row pitch | 2.2 / 5 |
| forest row pitch | 4 |
| matrix cell / cell gap | 11 / 0.5 |
| image tile gap | 0.8 |
| legend swatch / entry gap | 1.8 / 3.2 |

## Proportions (plot area)
- ROC, PR, calibration, agreement: square, equal limits.
- Lines and bars: about 4:3; height 30–40 mm, 30 unless detail needs more. Same height across a row.
- Rows (forest, horizontal bars): rows × pitch, never stretched.

## Anatomy
- Spines left and bottom, 0.5 pt, light. Grid only along the value axis being read.
- Data lines 1.1 pt, markers 3.2 pt, per-unit dots 1.4 pt (1.3 pt on bars) and faint.
- Small multiples (panels under about 25 mm) with several series: `lines.fine` (0.65 pt line, 2.3 pt marker, capless 0.5 pt intervals, no bands) and `axis.legend(kind="fine")`.
- Intervals are one fine glyph everywhere (`bars.whisker`: bars, rail, points, crosses, forest): 0.65 pt line, 2.8 pt caps, 0.3 pt white edge per side. Near-black on bars and rails; series colour on points, crosses and forest. On bars they sit on top and dots keep out of the strip around them. Box whiskers belong to the box: 0.7 pt, no caps.
- Bars: flat, no outline, start at zero. Cut or zoomed scales: see Narrow bands.
- Ticks: 4–6, round numbers; percent every 20. Shared quantity = shared limits.
- Labels: direct (`text.end_labels`) over legend. One legend per figure, top-left, same order as the data.
- No titles over the figure, boxes around panels, 3D, shadows, gradients, pie charts or dual y-axes.

## Narrow bands (scores close together)
Default 0 to 100 axes hide a 92 to 95 comparison. One cut mark for every plot: `0`, a straight white gap right across the panel with three dots on the axis line (the ellipsis: values left out), then a linear scale. A bar runs on through the gap in a pale tint of its colour carrying the same three dots, so it stays one bar. Same size on every figure.

| Showing | Do | Gallery |
|---|---|---|
| bars | `brk=85` on `bars.bars` or `bars.hbars` (no `axis.scale` on that axis afterwards) | fig5 a, c |
| points, lines | `zoom.zoomed(ax, "y", lo, hi)`: tight 1-2-5 limits, cut when above `floor` (0) | fig5 b |
| two metrics at once | zoom both axes, then `tradeoff.iso_f1`, `tradeoff.cross` | fig5 d |
| a scale you choose | `zoom.cut(ax, "y", (low, top))` | |
| the gap is the claim | add a paired difference panel: the strongest form | fig1 c |

- Set the cut before drawing on the axis. Size the axes first.
- `brk` sits below the lowest interval, round number. Same `brk` or limits in every panel of that quantity.
- Zoom to the intervals, not tighter: overlap must stay readable.
- Per-unit dots and boxes need their full spread: never on a cut scale.
- `save` adds the caption sentence. Claim "no difference": `zoom.flat_ok(ax)`.

## Radar (`radar.radar`)
- Only for one profile across 5 to 8 metrics: same unit, higher is better, at most 3 series.
- Round rings, one shared scale. The centre disc carries its value, which may exceed zero; no cut mark. State centre and ring step in the subheading.
- Subject: bold outline, light fill, value under each metric name. Interval = band.
- Area, shape and spoke order are not data. Pair it with a paired difference panel in the same metric order (fig6). Many reviewers prefer that panel alone.

## Images
- CT: named window (`images.window`), stated in caption. MRI: percentile window. Same window across compared tiles.
- True pixel aspect from spacing; same crop and orientation (radiological) across a row; no sharpening or interpolation of intensities.
- Columns = timepoint or method (heading on top); rows = case (label left, with selection rule).
- Scale bar on the first tile of each scale. Contours, not opaque fills. Reference drawn under predictions.
- Per-tile metric via `images.tag`. No burned-in names, dates or IDs.
