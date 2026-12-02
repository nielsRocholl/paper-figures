# Venues

Venue changes width, letter case and decimal mark only. Check the current author guide before submission.

| | `default` (Nature family) | `media` (Medical Image Analysis, Elsevier) | `lancet` |
|---|---|---|---|
| Widths mm | 89 / 136 / 183 | 90 / 140 / 190 | 75 / – / 154 |
| Panel letters | a, b, c | a, b, c | A, B, C |
| Decimal | 0.92 | 0.92 | 0·92 |
| Source status | from memory, official page needs login: verify | Elsevier artwork-sizing page (widths; 7 pt text, 6 pt min) | widths from Lancet artwork PDF via search snippet; letters and decimal from memory: verify |

- `default` widths also fit Medical Image Analysis; use `media` only if the production editor wants exact widths.
- The Lancet redraws many figures: deliver editable SVG or PDF plus the data.
- Raster images: ≥300 dpi at print size; check `images` tiles have enough native pixels.
- Other venue: add a `Venue` in `figkit/venues.py`; never change type sizes or spacing for it.
