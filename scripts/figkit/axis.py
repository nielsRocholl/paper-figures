"""Shared axis formats and the legend row."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FixedLocator, FuncFormatter

from figkit import tokens as T
from figkit.layout import page, text_at, text_mm
from figkit.text import num


def scale(ax: Axes, axis: str, lim: tuple, step: float, fmt: str = "{:.0f}", grid: bool = True) -> None:
    """Fixed limits, ticks and format. Scores in a narrow band: use zoom.zoomed or zoom.cut, which mark what is left out."""
    assert axis in ("x", "y"), f"axis {axis!r} vs expected 'x' or 'y'"
    ticks = np.arange(lim[0], lim[1] + step / 2, step)
    a = ax.xaxis if axis == "x" else ax.yaxis
    (ax.set_xlim if axis == "x" else ax.set_ylim)(*lim)
    a.set_major_locator(FixedLocator(ticks))
    a.set_major_formatter(FuncFormatter(lambda v, _: num(v, fmt)))
    if grid:
        a.grid(True)


def hide(ax: Axes, axis: str) -> None:
    side = "bottom" if axis == "x" else "left"
    ax.spines[side].set_visible(False)
    ax.tick_params(axis=axis, which="both", length=0, **{f"label{side}": False})


def legend(fig: Figure, series: list, left: float, top: float, kind: str = "bar", stack: bool = False) -> float:
    """Swatch + name per series at (left, top) mm; returns the right edge. Prefer text.end_labels for lines."""
    assert kind in ("bar", "line", "marker"), f"kind {kind!r} vs expected bar, line or marker"
    W, H = page(fig)
    sw = T.SWATCH_LINE if kind == "line" else T.SWATCH
    x, y, right = left, top + T.SWATCH / 2, left
    for s in series:
        if kind == "bar":
            fig.add_artist(Rectangle((x / W, 1 - (y + sw / 2) / H), sw / W, sw / H, transform=fig.transFigure, color=s.color, lw=0))
        else:
            if kind == "line":
                fig.add_artist(Line2D([x / W, (x + sw) / W], [1 - y / H] * 2, transform=fig.transFigure, color=s.line or s.color, lw=T.LW_DATA, ls=s.dash or "-"))
            fig.add_artist(Line2D([(x + sw / 2) / W], [1 - y / H], transform=fig.transFigure, marker=s.marker, ms=T.MARKER_PT, color=s.color, mec=s.line or s.color, mew=0.4, ls="none"))
        weight = "bold" if s.strong else "normal"
        text_at(fig, x + sw + T.LABEL_SPACE, y, s.name, va="center", fontweight=weight)
        end = x + sw + T.LABEL_SPACE + text_mm(fig, s.name, T.PT_BODY, weight)
        right = max(right, end)
        x, y = (left, y + T.LINE) if stack else (end + T.LEGEND_SPACE, y)
    return right
