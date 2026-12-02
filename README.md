# paper-figures

A Claude Code skill for scientific paper figures in one fixed design language: layout in mm, one type scale and palette, intervals and n on every estimate, one message per figure. Data plots and image panels only.

## Install
```bash
git clone https://github.com/nielsRocholl/paper-figures ~/.claude/skills/paper-figures
```
Update:
```bash
git -C ~/.claude/skills/paper-figures pull
```
Needs Python 3.9+ with matplotlib and numpy. Then ask Claude for a figure, or type `/paper-figures`.

## Gallery (synthetic data)
![Method comparison](examples/gallery/fig1_comparison.png)
![Curves](examples/gallery/fig2_curves.png)
![Relations](examples/gallery/fig3_relations.png)
![Image panels](examples/gallery/fig4_images.png)
![Close scores: broken and zoomed axes](examples/gallery/fig5_narrow_band.png)
![Radar with paired differences](examples/gallery/fig6_radar.png)
![Grouped method rows: found, false and rates](examples/gallery/fig7_rows.png)

Start at [SKILL.md](SKILL.md).
