"""Distributions: box with every unit beside it, and ECDF. Preferred over mean bars for per-case metrics."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import Rectangle

from figkit import tokens as T
from figkit.bars import jitter
from figkit.layout import mm_per_unit


def box_strip(ax: Axes, groups: list, values: list, series: list, ylim: tuple) -> None:
    """One box per (group, series): median, IQR, whiskers to 1.5 IQR; all units as dots right of the box.
    values[s][g] is a 1-D array. n goes under each group name."""
    S, G = len(series), len(groups)
    assert len(values) == S and all(len(v) == G for v in values), f"values must be {S} series x {G} groups"
    ax.set_xlim(-0.5, G - 0.5)
    ax.set_ylim(*ylim)
    unit = mm_per_unit(ax)[0]
    slot = 2 * T.BOX_W + T.BOX_SPACE
    need = S * slot + T.GROUP_SPACE
    assert need <= unit + 1e-6, f"group needs {need:.1f} mm vs {unit:.1f} mm available; widen the panel or use fewer groups"
    w = T.BOX_W / unit
    for s, ser in enumerate(series):
        for g in range(G):
            v = np.asarray(values[s][g], float)
            x = g + (s - (S - 1) / 2) * slot / unit - w / 2
            q1, med, q3 = np.percentile(v, [25, 50, 75])
            lo, hi = v[v >= q1 - 1.5 * (q3 - q1)].min(), v[v <= q3 + 1.5 * (q3 - q1)].max()
            edge = ser.line or ser.color
            ax.plot([x, x], [lo, q1], color=edge, lw=T.LW_BOX, zorder=2)
            ax.plot([x, x], [q3, hi], color=edge, lw=T.LW_BOX, zorder=2)
            ax.add_patch(Rectangle((x - w / 2, q1), w, q3 - q1, facecolor="white", edgecolor=edge, lw=T.LW_BOX, zorder=3))
            ax.plot([x - w / 2, x + w / 2], [med, med], color=edge, lw=T.LW_DATA * 1.4, solid_capstyle="butt", zorder=4)
            ax.scatter(x + w + jitter(v) * 0.8 * w, v, s=T.DOT_PT ** 2, color=edge, alpha=T.DOT_ALPHA, lw=0, zorder=3, clip_on=False)
    n = [{len(values[s][g]) for s in range(S)} for g in range(G)]
    ax.set_xticks(range(G), [f"{name}\nn = {'/'.join(str(i) for i in sorted(k))}" for name, k in zip(groups, n)])
    ax.tick_params(axis="x", length=0, labelcolor=T.INK)
    ax.yaxis.grid(True)


def ecdf(ax: Axes, values: np.ndarray, s) -> None:
    """Step ECDF in percent with a marker at the median."""
    v = np.sort(np.asarray(values, float))
    y = 100 * np.arange(1, len(v) + 1) / len(v)
    ax.plot(v, y, drawstyle="steps-post", color=s.line or s.color, lw=T.LW_DATA, ls=s.dash or "-", zorder=3)
    ax.plot([np.median(v)], [50], ls="none", marker=s.marker, ms=T.MARKER_PT, color=s.color, mec="white", mew=0.5, zorder=4)
