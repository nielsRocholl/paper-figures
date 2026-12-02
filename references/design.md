# Design

Values live in `scripts/figkit/tokens.py`; if this page disagrees, tokens win.

## Colour: meaning only
| Role | Use | Constructor |
|---|---|---|
| Subject (ours, intervention, AI) | indigo `#4F46C5`, bold name | `T.ours` |
| Variant or ablation of subject | indigo tint, dashed | `T.ours_variant` |
| Comparators (max 3) | warm greys; square, diamond, triangle | `T.comparator(name, i)` |
| Classes without a subject (max 5) | blue, brick, light green, purple, ochre | `T.category(name, i)` |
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

Max height 170 mm. Prefer short and wide. Place with `layout.columns` + `layout.panel`; same `head` for all panels of a row.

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
| horizontal bar / row pitch | 2.2 / 4.6 |
| forest row pitch | 4 |
| matrix cell / cell gap | 11 / 0.5 |
| image tile gap | 0.8 |
| legend swatch / entry gap | 1.8 / 3.2 |

## Proportions (plot area)
- ROC, PR, calibration, agreement: square, equal limits.
- Lines and bars: about 4:3; height 30–40 mm. Same height across a row.
- Rows (forest, horizontal bars): rows × pitch, never stretched.

## Anatomy
- Spines left and bottom, 0.5 pt, light. Grid only along the value axis being read.
- Data lines 1.1 pt, markers 3.2 pt, per-unit dots 1.4 pt and faint.
- Error bars must read first: 1 pt, 4.2 pt caps, white rim, drawn on top. Near-black on bars; series colour on lines. Dots keep out of the strip around them.
- Bars: flat, no outline, start at zero. Truncated position axes: `axis.scale(..., broken=True)`, same limits in all panels of that quantity.
- Ticks: 4–6, round numbers; percent every 20. Shared quantity = shared limits.
- Labels: direct (`text.end_labels`) over legend. One legend per figure, top-left, same order as the data.
- No titles over the figure, boxes around panels, 3D, shadows, gradients, pie charts or dual y-axes.

## Images
- CT: named window (`images.window`), stated in caption. MRI: percentile window. Same window across compared tiles.
- True pixel aspect from spacing; same crop and orientation (radiological) across a row; no sharpening or interpolation of intensities.
- Columns = timepoint or method (heading on top); rows = case (label left, with selection rule).
- Scale bar on the first tile of each scale. Contours, not opaque fills. Reference drawn under predictions.
- Per-tile metric via `images.tag`. No burned-in names, dates or IDs.
