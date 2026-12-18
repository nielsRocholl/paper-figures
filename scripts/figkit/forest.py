"""Forest rows: estimate and interval per row against a null line, numbers in a right-hand column."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.ticker import FixedLocator, FuncFormatter, NullLocator

from figkit import tokens as T
from figkit.bars import whisker
from figkit.text import interval, num
from figkit.zoom import watch


def forest(ax: Axes, labels: list, est, lo, hi, s, xlim: tuple, ticks: list, null: float = 0.0, log: bool = False,
           fmt: str = "{:.1f}", header: str = "", y: list | None = None) -> None:
    """Rows top to bottom as given (sort first), intervals as bars.whisker. Filled marker: interval excludes `null`; open: includes it.
    log=True for ratios (null=1). Plot height should be len(labels) * ROW_PITCH.
    y: row positions for rows in blocks (under layout.band); the caller then sets ylim first."""
    n = len(labels)
    assert len(est) == len(lo) == len(hi) == n, f"est {len(est)}, lo {len(lo)}, hi {len(hi)} vs expected {n}"
    assert xlim[0] < null < xlim[1], f"xlim {xlim} vs expected to contain the null {null}"
    assert min(lo) >= xlim[0] and max(hi) <= xlim[1], f"intervals {min(lo):.2f}..{max(hi):.2f} vs xlim {xlim}; widen xlim"
    if log:
        ax.set_xscale("log")
    ax.set_xlim(*xlim)
    if y is None:
        y = range(n)
        ax.set_ylim(n - 0.5, -0.5)
    ax.xaxis.set_major_locator(FixedLocator(ticks))
    ax.xaxis.set_minor_locator(NullLocator())
    ax.xaxis.set_major_formatter(FuncFormatter(lambda v, _: num(v, "{:g}")))
    ax.axvline(null, color=T.INK3, lw=T.LW_REF, zorder=1)
    ax.xaxis.grid(True)
    right = dict(xycoords=("axes fraction", "data"), textcoords="offset points", ha="left", va="center", fontsize=T.PT_NOTE, color=T.INK2, annotation_clip=False)
    for i, e, a, b in zip(y, est, lo, hi):
        clear = a > null or b < null
        whisker(ax, i, a, b, color=s.line or s.color, horizontal=True, z=2, ls=ls)
        ax.plot([e], [i], ls="none", marker="o", ms=T.MARKER_PT, mew=0.7, mec=s.color, mfc=s.color if clear else "white", zorder=3)
        ax.annotate(interval(e, a, b, fmt, signed=not log), (1, i), xytext=(4, 0), **right)
    if header:
        ax.annotate(header, (1, -0.5), xytext=(4, 4), **{**right, "va": "bottom", "color": T.INK})
    ax.set_yticks(list(y), labels)
    ax.tick_params(axis="y", length=0, labelcolor=T.INK)
    ax.spines["left"].set_visible(False)


def dots(ax: Axes, y, est, lo, hi, series: list, fmt: str = "{:.1f}", ls: str | tuple = "-") -> None:
    """One estimate per row with its interval and its value in a right-hand column; est/lo/hi/y shaped (series, groups).
    Each row wears its Series colour and marker. No null line: for rates, not differences. `ls` dashes the interval lines (a second statistic in the same rows). Set limits (zoom.zoomed) first."""
    y, est, lo, hi = (np.asarray(v, float) for v in (y, est, lo, hi))
    assert y.shape == est.shape == lo.shape == hi.shape == (len(series), est.shape[1]), f"y {y.shape}, est {est.shape} vs expected ({len(series)}, groups)"
    for k, s in enumerate(series):
        for g in range(est.shape[1]):
            whisker(ax, y[k, g], lo[k, g], hi[k, g], color=s.line or s.color, horizontal=True, z=2, ls=ls)
            ax.plot([est[k, g]], [y[k, g]], ls="none", marker=s.marker, ms=T.MARKER_PT, mew=0.5, color=s.color, mec=s.line or "white", zorder=3, clip_on=False)
            ax.annotate(num(est[k, g], fmt), (1, y[k, g]), xycoords=("axes fraction", "data"), xytext=(4, 0), textcoords="offset points", ha="left", va="center",
                        fontsize=T.PT_BODY, color=T.INK if s.strong else T.INK2, fontweight="bold" if s.strong else "normal", annotation_clip=False)
    ax.set_yticks([])
    ax.spines["left"].set_visible(False)
    watch(ax, "x", est)
