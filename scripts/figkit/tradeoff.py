"""Two metrics at once (recall and precision): a point with an interval in both directions, and iso-F1 guides."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes

from figkit import tokens as T
from figkit.bars import whisker
from figkit.text import halo, num


def cross(ax: Axes, x: tuple, y: tuple, s, offset_pt: tuple = (4, 4)) -> None:
    """x and y are (estimate, lo, hi), drawn as two whiskers. The series is named at the point; move the name with offset_pt (sign sets alignment)."""
    color = s.line or s.color
    z = 5 if s.strong else 3
    whisker(ax, y[0], x[1], x[2], color=color, horizontal=True, z=z)
    whisker(ax, x[0], y[1], y[2], color=color, z=z)
    ax.plot([x[0]], [y[0]], ls="none", marker=s.marker, ms=T.MARKER_PT * 1.5, color=s.color, mec="white", mew=0.7, zorder=z + 0.5)
    ax.annotate(s.name, (x[0], y[0]), xytext=offset_pt, textcoords="offset points", ha="left" if offset_pt[0] > 0 else "right",
                va="bottom" if offset_pt[1] > 0 else "top", fontsize=T.PT_BODY, color=T.ACCENT if s.strong else T.INK2,
                fontweight="bold" if s.strong else "normal", path_effects=halo(), zorder=8)


def iso_f1(ax: Axes, f: float, top: float = 100.0, strong: bool = False) -> None:
    """Curve of constant F1 = f in recall (x) by precision (y), labelled where it leaves the top or right edge.
    Set the limits first. `strong` marks the curve through the subject's point."""
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    x0, y0 = getattr(ax, "fk_cut", {}).get("x", x0), getattr(ax, "fk_cut", {}).get("y", y0)  # nothing is linear below a cut
    r = np.linspace(max(x0, f / 2 + top * 1e-4), x1, 600)
    p = f * r / (2 * r - f)
    ok = (p >= y0) & (p <= y1)
    if not ok.any():
        return
    ax.plot(r[ok], p[ok], color=T.ACCENT_MID if strong else T.RULE, lw=T.LW_REF, ls=(0, (3, 2)) if strong else "-", zorder=1)
    if strong:
        return
    at = lambda v: f * v / (2 * v - f)  # noqa: E731  (the curve is symmetric in recall and precision)
    if x0 <= at(y1) <= x1:  # leaves through the top edge
        xy, off, ha, va = (at(y1), y1), (2, -1), "left", "top"
    elif y0 <= at(x1) <= y1:  # through the right edge
        xy, off, ha, va = (x1, at(x1)), (-1, 1), "right", "bottom"
    else:  # enters through the left edge
        xy, off, ha, va = (x0, at(x0)), (3, 1), "left", "bottom"
    ax.annotate(f"F1 {num(f, '{:g}')}", xy, xytext=off, textcoords="offset points", ha=ha, va=va, fontsize=T.PT_NOTE, color=T.INK2, path_effects=halo(), zorder=2)
