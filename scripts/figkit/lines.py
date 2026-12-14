"""Point series, curves with bands, reference lines and Kaplan-Meier with its number-at-risk table."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.transforms import ScaledTranslation

from figkit import tokens as T
from figkit.bars import whisker
from figkit.color import contrast
from figkit.zoom import watch


def _marker(s) -> dict:
    edge = (s.line or s.color) if contrast(s.color, "#FFFFFF") < 3 else "white"
    return dict(marker=s.marker, ms=T.MARKER_PT, color=s.color, mec=edge, mew=0.5, ls="none")


def points(ax: Axes, x, y, lo, hi, s, k: int = 0, n: int = 1, join: bool = True) -> None:
    """Series k of n over ordinal x with capped intervals, dodged by a fixed offset in points."""
    tr = ax.transData + ScaledTranslation((k - (n - 1) / 2) * T.DODGE_PT / 72, 0, ax.figure.dpi_scale_trans)
    if join:
        ax.plot(x, y, color=s.line or s.color, lw=T.LW_DATA, ls=s.dash or "-", transform=tr, zorder=3)
    for xi, a, b in zip(x, lo, hi):
        whisker(ax, xi, a, b, color=s.line or s.color, transform=tr, z=2.5)
    ax.plot(x, y, transform=tr, zorder=3.5, clip_on=False, **_marker(s))
    ax.fk_reach = (n - 1) / 2 * T.DODGE_PT  # how far the outermost series sits from its x; end_labels clears it
    watch(ax, "y", y)


def fine(ax: Axes, x, y, lo, hi, s, k: int = 0, n: int = 1) -> None:
    """Series k of n in a small multiple: thin joined points, each interval a capless line, series shifted sideways by a hair.
    For panels under about 25 mm, where bands pile into one another and the full dodge of `points` reads as another x."""
    tr = ax.transData + ScaledTranslation((k - (n - 1) / 2) * T.FINE_DODGE_PT / 72, 0, ax.figure.dpi_scale_trans)
    color = s.line or s.color
    ax.vlines(x, lo, hi, color=color, lw=T.FINE_WHISKER, transform=tr, zorder=2.5)
    ax.plot(x, y, color=color, lw=T.FINE_LW_STRONG if s.strong else T.FINE_LW, ls=s.dash or "-", transform=tr, zorder=3)
    ms = T.FINE_MARKER_PT * T.FINE_MARKER_SCALE.get(s.marker, 1.0)
    ax.plot(x, y, transform=tr, zorder=3.5, clip_on=False, **{**_marker(s), "ms": ms, "mec": color, "mew": 0.3})
    watch(ax, "y", y)


def curve(ax: Axes, x, y, lo, hi, s, step: bool = False) -> None:
    """Continuous curve with its interval as an edgeless band."""
    ax.fill_between(x, lo, hi, color=s.color, alpha=T.BAND_ALPHA, lw=0, step="post" if step else None, zorder=2)
    ax.plot(x, y, color=s.line or s.color, lw=T.LW_DATA, ls=s.dash or "-", drawstyle="steps-post" if step else "default", zorder=3, clip_on=False)


def operating_point(ax: Axes, x: float, y: float, s) -> None:
    ax.plot([x], [y], zorder=4, clip_on=False, **{**_marker(s), "ms": T.MARKER_PT * 1.5})


def reference(ax: Axes, kind: str, at: float = 0.0) -> None:
    """'identity' (chance on ROC, perfect calibration), 'h' or 'v' line at `at`."""
    kw = dict(color=T.INK3, lw=T.LW_REF, ls=(0, (3, 2)), zorder=1)
    if kind == "identity":
        ax.plot([0, 1], [0, 1], transform=ax.transAxes, **kw)
    elif kind == "h":
        ax.axhline(at, **kw)
    elif kind == "v":
        ax.axvline(at, **kw)
    else:
        raise ValueError(f"kind {kind!r} vs expected identity, h or v")


def censor_ticks(ax: Axes, t, surv, s) -> None:
    ax.plot(t, surv, ls="none", marker="|", ms=T.CENSOR_PT, mew=T.LW_CENSOR, color=s.line or s.color, zorder=4, clip_on=False)


def at_risk(ax: Axes, times: list, counts: list, series: list, drop_mm: float = T.FOOT_LABEL) -> None:
    """Number-at-risk rows under the x axis (required for survival curves). counts[s][t]. The panel needs
    drop_mm + (len(series) + 1) * LINE of space below its plot area."""
    def put(x, row, s, **kw):
        ax.annotate(s, (x, 0), xycoords=("data", "axes fraction"), xytext=(0, -(drop_mm + row * T.LINE) / T.PT_MM), textcoords="offset points",
                    va="baseline", fontsize=T.PT_NOTE, annotation_clip=False, **{"ha": "center", **kw})

    x0 = ax.get_xlim()[0]
    put(x0, 0.3, "Number at risk", ha="left", color=T.INK)
    for r, (row, s) in enumerate(zip(counts, series)):
        ax.plot([-6.5 / 72], [-(drop_mm + (r + 1.3) * T.LINE - 0.7) * T.MM], transform=ax.figure.dpi_scale_trans + ScaledTranslation(0, 0, ax.transAxes),
                clip_on=False, **_marker(s))
        for t, c in zip(times, row):
            put(t, r + 1.3, f"{c:,}", color=T.INK2)
