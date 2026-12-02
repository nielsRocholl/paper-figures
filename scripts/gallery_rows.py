"""Gallery figure for grouped method rows: found and false counts from one zero, rates beside them. All numbers are synthetic."""

from __future__ import annotations

import numpy as np

from figkit import axis, bars, forest, layout, zoom
from figkit import tokens as T
from figkit.export import Caption, save

METHODS = [T.ours("Ours"), T.comparator("Baseline A", 0), T.comparator("Baseline B", 1)]
GROUPS = ("Easy cases", "Hard cases")


def fig_rows(out: str, rng) -> dict:
    total = np.array([900, 400])
    found = np.array([[880, 352], [855, 330], [840, 338]])
    wrong = np.array([[20, 28], [22, 150], [44, 118]])
    block = T.GROUP_BAND + T.GROUP_PAD + len(METHODS) * T.HBAR_PITCH
    h = len(GROUPS) * block + T.GROUP_PAD
    y = np.array([[g * (block + T.GROUP_PAD) + T.GROUP_BAND + T.GROUP_PAD + (k + 0.5) * T.HBAR_PITCH for g in range(2)] for k in range(3)])
    top = 5.0
    plot = top + layout.head_mm(True)
    fig = layout.figure("double", plot + h + T.FOOT_TICKS + 2)
    axis.legend(fig, [T.Series("False", T.FALSE), T.Series("Found, ours", T.ACCENT, strong=True), T.Series("Found, baselines", T.INK3), T.Series("Missed", T.TRACK)], T.MARGIN, 1.0)
    cells = layout.columns(fig, [1.9, 1, 1])
    names = [s.name for s in METHODS]
    ax = layout.panel(fig, cells[0], top, h, "a", "Detections", "false to the left; track = all true objects", axis_w=layout.label_w(fig, names) + 2)
    ax.set_ylim(h, 0)
    colors = [T.ACCENT if s.strong else T.INK3 for s in METHODS for _ in GROUPS]
    bars.diverging(ax, y.ravel(), wrong.ravel(), found.ravel(), np.tile(total, 3), colors, [s.strong for s in METHODS for _ in GROUPS])
    for k, s in enumerate(METHODS):
        for g in range(2):
            layout.text_at(fig, T.MARGIN + T.LABEL_SPACE, plot + y[k, g], s.name, va="center", color=T.ACCENT if s.strong else T.INK2, fontweight="bold" if s.strong else "normal")
    rates = (100 * found / (found + wrong), 100 * found / total)
    for cell, letter, title, v in zip(cells[1:], "bc", ("Precision (%)", "Recall (%)"), rates):
        ax = layout.panel(fig, cell, top, h, letter, title, "higher is better", axis_w=0, right_w=7)
        ax.set_ylim(h, 0)
        zoom.zoomed(ax, "x", np.min(rates) - 3, 100)
        forest.dots(ax, y, v, v - 3, np.minimum(v + 3, 100), METHODS)
    for g, name in enumerate(GROUPS):
        layout.band(fig, plot + g * (block + T.GROUP_PAD), name, f"{total[g]:,} true objects")
    return save(fig, out, "fig7_rows", Caption(
        claim="Ours draws far fewer false detections than both baselines in hard cases",
        panels={"a": "found and missed on a track of all true objects, false ones to the left with their count", "b": "precision", "c": "recall"},
        n="900 and 400 true objects", uncertainty="illustrative intervals", test="none, descriptive", notes="Synthetic data, layout reference only."))
