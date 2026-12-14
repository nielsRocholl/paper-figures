# Reviewer checklist

Run before handing over. Report each failed item to the user; do not paper over it.

## Statistics
- [ ] n = independent units (patients) and observations (lesions, scans), per group.
- [ ] Interval type named (95% CI, SD, IQR) and method (bootstrap B, resampled unit). No bare SEM.
- [ ] Clustered data resampled or modelled at patient level.
- [ ] Paired data analysed as paired; differences shown.
- [ ] Test named, two-sided or margin, multiplicity correction, exact P, effect size with CI. Stars alone: no.
- [ ] Non-inferiority: margin drawn on the forest plot.
- [ ] Distribution visible, not only the mean. Outliers and exclusions kept or counted.
- [ ] Missing or not-computable values shown and explained, never plotted as zero.

## Fair comparison
- [ ] Same test cases for all methods; stated if not.
- [ ] Baselines named with version or reference; same preprocessing and inputs.
- [ ] Internal and external results separated and labelled.
- [ ] Segmentation: overlap and boundary metric, plus detection rate; size subgroups.
- [ ] Detection: operating point fixed before testing; FP per scan.
- [ ] Bars from zero, or cut with the gap-and-dots mark (dots on the axis and in each bar); zoomed axes cut the same way; radar centre value named. Intervals shown, so a zoom cannot overstate a gap.
- [ ] Close scores visibly separable at print size.

## Images
- [ ] Case selection rule stated (percentile or random); at least one failure.
- [ ] Window, plane, scale bar, orientation.
- [ ] Same processing across compared tiles; any enhancement or crop declared.
- [ ] De-identified: pixels and filenames. Licence of public images allows reuse and is cited.

## Caption
`export.Caption` fields, in order: claim (bold first sentence), panels a/b/c, n, uncertainty, test, notes (abbreviations, window, selection). Every abbreviation, colour, line and symbol explained. Self-contained.

## Production
- [ ] Vector PDF, fonts editable (Type 42), column width, scale 1.0.
- [ ] No bigger than needed: would it hold one column narrower or shorter? ([design.md](design.md), Size)
- [ ] Colour is never the only cue (names, position or labels carry it too); `save(..., proof=True)` only when asked.
- [ ] Every number in the figure traces to a results file; script reruns.
- [ ] Remind the user of any flow diagram the reporting guideline requires (STARD, CONSORT, STROBE, CLAIM); drawn outside this skill.
