---
name: paper-figures
description: Make publication figures for scientific journals (Medical Image Analysis, Nature family, The Lancet family, IEEE, theses, books) in one fixed design language, with the statistics reviewers demand and one clear message per figure. Use this whenever the user asks for a figure, plot, chart, graph, panel, forest plot, ROC or Kaplan-Meier curve, precision-recall or radar chart, confusion matrix, qualitative image grid, or asks to restyle, fix, review or caption a figure for a paper, manuscript, supplement, thesis or rebuttal, even if they do not say "journal". Also use for any matplotlib code that ends up in a LaTeX or Word manuscript. Data figures only: not for method, pipeline or architecture diagrams.
---

# Paper figures

Goal: figures from unrelated projects look like one book, and a reader who only skims the figures gets the paper.

Scope: figures that show data (plots and image panels). Method, pipeline and architecture diagrams are out of scope: say so, do not improvise one in this style.

## Workflow
1. **Claim.** Write one sentence per figure: "X does Y by Z (number, interval)". No sentence, no figure. Confirm it with the user if the data allow several.
2. **Check the data** against the claim: independent unit, n, pairing, variability. Missing facts: ask or compute, never invent.
3. **Pick plot** per panel: [references/plots.md](references/plots.md).
4. **Look at the closest gallery figure**: [examples/README.md](examples/README.md).
5. **Size** it: the smallest width and height that hold the content ([design.md](references/design.md), Size).
6. **Build** with `scripts/figkit`, following [references/design.md](references/design.md). Venue: [references/venues.md](references/venues.md).
7. **Save** with `figkit.export.save`; fix every audit error in the layout, never by editing the audit.
8. **Look** at the PNG. Run the skim test below. Iterate until clean. Colour variants only when the user asks (`save(..., proof=True)` writes greyscale and deuteranopia).
9. **Check** [references/rigor.md](references/rigor.md), then hand over PDF, caption and anything still missing.

## Non-negotiables (what makes it one design language)
- Import figkit. No hand-set rcParams, hex colours, font sizes, `tight_layout`, `constrained_layout`, `bbox_inches="tight"` or seaborn themes.
- A new number or colour goes into `figkit/tokens.py` first; a new mark type goes into figkit with the same tokens.
- Page width is a column width; include at scale 1.0. Never rescale in LaTeX or Word.
- Paper space is scarce: no figure bigger than its content needs. Simple figure = small figure; only dense, fine-grained or multi-factor data earns a wide or tall one.
- One method = one `Series` (colour, marker, dash) in every figure of a paper. Define them once per paper.
- Every estimate shows its interval; every figure states n.
- Close scores stay visible: 92 against 95 never sits on a plain 0 to 100 axis. Break or zoom and mark it ([design.md](references/design.md), Narrow bands). `save` refuses hidden differences.

## Story
- One figure, one claim. One panel, one question. Cut panels that do not serve the claim (supplement).
- Reading order a→b→c, left to right, top to bottom: context, main result, why or where it holds, limits.
- The subject is accent and bold; everything else is grey. If all is coloured, nothing is.
- Show the comparison directly: paired difference panel instead of asking the reader to subtract.
- Sort rows by effect, not alphabet. Put the compared things adjacent, on shared axes.
- Inside the figure: names, units, numbers. The sentence lives in the caption's first line (the claim).
- Typical arc of the data figures: main result; robustness and subgroups; images including failures; clinical meaning or limits.

**Skim test** (view the PNG small, ignore the caption): which method or group matters? which direction is better? how big and how certain is the effect? Any "cannot tell" = redesign.

## Run
```python
from figkit import layout, bars, axis, tokens as T
from figkit.export import Caption, save

M = [T.ours("Ours"), T.comparator("nnU-Net")]
fig = layout.figure("single", 55)                     # venue="default" | "media" | "lancet"
ax = layout.panel(fig, layout.columns(fig, 1)[0], top=5, height=32, letter="a", title="DSC (%)",
                  sub="n = 60 patients", head=layout.head_mm(True, values=True))
bars.bars(ax, ["Internal", "External"], M, est, lo, hi, ylim=(0, 100))   # arrays (series, groups)
axis.scale(ax, "y", (0, 100), 20)
axis.legend(fig, M, T.MARGIN, 1)
save(fig, "figures", "fig2", Caption(claim=..., panels={"a": ...}, n=..., uncertainty=..., test=...))
```
```bash
PYTHONPATH=<this skill>/scripts python make_fig2.py
```
Needs matplotlib and numpy (missing: `uv run --no-project --with matplotlib --with numpy python make_fig2.py`). Fonts are bundled. Keep one script per figure in the paper's repo; data in, files out, rerunnable. Install on another machine: `git clone https://github.com/nielsRocholl/paper-figures ~/.claude/skills/paper-figures`, update with `git pull`; host without GitHub access: `scripts/install.sh <ssh-host>`.

`scripts/gallery*.py` holds a working block for every plot type; rendered results are in `examples/gallery/`. Start from the closest block.
