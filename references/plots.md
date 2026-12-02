# Which plot

| Question | Plot | figkit | Must show |
|---|---|---|---|
| Which method is better (summary) | grouped bars, ≤4 series | `bars.bars` | CI, per-unit dots, value row |
| Same, but scores within a few points | cut bars or zoomed points | `bars.bars(brk=)`, `hbars(brk=)`, `zoom.zoomed` | cut mark, CI, paired difference |
| Two metrics trading off (recall, precision) | crosses with iso-F1 | `tradeoff.cross`, `tradeoff.iso_f1` | CI both ways, direct names |
| One profile over 5–8 metrics | radar, ≤3 series | `radar.radar` | CI band, ring values, difference panel |
| Per-case metric (DSC, HD95, volume error) | box + all units | `dist.box_strip` | n per group |
| Whole distribution, tails | ECDF | `dist.ecdf` | median |
| Is the gain real, per subgroup | forest of paired differences | `forest.forest` | null line, numbers; sorted |
| Ratios (HR, OR, RR) | forest, log axis | `forest.forest(log=True, null=1)` | events and n per row (in label) |
| Effect of a condition (noise, size, dose) | points with intervals | `lines.points` | dodge; ordinal x labelled |
| Continuous trend, training curve | curve + band | `lines.curve` | band definition; seeds ≥3 |
| Found and false counts per method, with their rates | diverging bars + dot rows under group bands | `bars.diverging`, `forest.dots`, `layout.band` | one scale per group, false count, rate CIs (fig7); paired differences below with `forest.forest(y=...)` |
| Discrimination | ROC or PR | `lines.curve`, `operating_point`, `reference` | CI band, AUC (CI), chance or prevalence line |
| Calibration | points + identity | `lines.points`, `reference("identity")` | bin counts |
| Detection across thresholds | FROC | `lines.curve` | FP per scan on log x |
| Time to event | Kaplan–Meier | `stats.kaplan_meier`, `curve(step=True)`, `censor_ticks`, `at_risk` | numbers at risk, HR (CI), censoring |
| Agreement of two measurements | scatter + identity; Bland–Altman | `matrix.agreement` | n, limits of agreement |
| Class confusion | matrix with values | `matrix.matrix` | row n |
| Ranked categories, error sources | horizontal bars | `bars.hbars` | CI, sorted |
| Composition | 100% rows | `bars.stacked` | n per row, ≤5 classes |
| What does it look like | image grid | `images.*` | median and failure cases, scale, window |

- n < 10 per group: dots only, no box or bar.
- n > ~100 per group: box or ECDF instead of bar dots. Dense scatter: hexbin with log counts, `SEQUENTIAL`.
- More than 4 series: small multiples with shared axes, or a table.
- Exact numbers matter more than shape: table, not figure.
- Plot missing from figkit: add it to figkit with tokens, add a gallery block, then use it.

## Intervals (`figkit.stats`)
`bootstrap(values, units)`, `paired_delta(a, b, units)` (resample patients), `wilson(k, n)` (independent trials only), `p_text(p)`.
