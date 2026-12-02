"""Scores in a narrow band: cut axes with the one cut mark, and the check that refuses hidden differences."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.colors import to_rgb
from matplotlib.transforms import ScaledTranslation, blended_transform_factory

from figkit import tokens as T
from figkit.axis import scale
from figkit.layout import mm_per_unit
from figkit.text import num


def band(lo, hi, top: float = 100.0, intervals: int = 4) -> tuple:
    """((lower, upper), step): the tightest limits on a 1-2-5 step that hold every interval in at most `intervals` steps."""
    a, b = float(np.min(lo)), float(np.max(hi))
    assert a <= b <= top, f"data {a} to {b} vs expected ordered and at most top={top}"
    for step in (m * 10.0 ** k for k in range(-4, 5) for m in (1, 2, 5)):
        low, high = np.floor(a / step + 1e-9) * step, np.ceil(b / step - 1e-9) * step
        if high - low < step / 2:
            low -= step
        if high - low <= intervals * step + step / 2:
            return (round(float(low), 6), round(float(min(high, top)), 6)), step
    raise ValueError(f"no tick step for data {a} to {b}")


def zoomed(ax: Axes, axis: str, lo, hi, top: float = 100.0, fmt: str = "{:g}", grid: bool = True, floor: float = 0.0) -> tuple:
    """Position axis (points, curves, crosses) fitted to the intervals. Skipping `floor` keeps it in view across the cut mark."""
    lim, step = band(lo, hi, top)
    if lim[0] > floor:
        cut(ax, axis, lim, step, floor, fmt, grid)
    else:
        scale(ax, axis, lim, step, fmt, grid)
    return lim


def cut(ax: Axes, axis: str, lim: tuple, step: float | None = None, floor: float = 0.0, fmt: str = "{:g}", grid: bool = True) -> float:
    """The one cut axis of the language: `floor`, the cut mark, then lim linearly. The floor-to-lim[0] stub is CUT_STUB_MM long on
    every figure. Returns the axis position labelled `floor`, where bars start. Nothing but bars may be drawn below lim[0];
    each bar calls bridge."""
    low, top = lim
    assert floor < low < top, f"lim {lim} vs expected above floor {floor}"
    step = step or band([low], [top], top, 3)[1]
    length = ax.get_window_extent().bounds[2 if axis == "x" else 3] / ax.figure.dpi / T.MM
    pad = T.CUT_STUB_MM * (top - low) / (length - T.CUT_STUB_MM)
    ticks = np.arange(low, top + step / 2, step)
    (ax.set_xlim if axis == "x" else ax.set_ylim)(low - pad, top)
    (ax.set_xticks if axis == "x" else ax.set_yticks)([low - pad, *ticks], [num(v, fmt) for v in (floor, *ticks)])
    if grid:
        (ax.xaxis if axis == "x" else ax.yaxis).grid(True)
    mark(ax, axis, low - pad / 2)
    ax.fk_cut = {**getattr(ax, "fk_cut", {}), axis: low}
    note(ax.figure, "Three dots in a gap of an axis mark values left out of that axis.")
    return low - pad


def mark(ax: Axes, axis: str, at: float) -> None:
    """The cut mark, at value `at` of `axis`: a straight white gap right across the plot (it cuts bars, grid, rails and the
    axis line alike) with an ellipsis of three dots on the axis line, the sign for values left out."""
    width, height = (v / ax.figure.dpi / T.MM for v in ax.get_window_extent().bounds[2:])
    length, across = (width, height) if axis == "x" else (height, width)
    lim = ax.get_xlim() if axis == "x" else ax.get_ylim()
    mid = (at - lim[0]) / (lim[1] - lim[0]) * length  # mm from the plot's lower-left corner
    tr = ax.figure.dpi_scale_trans + ScaledTranslation(0, 0, ax.transAxes)  # inches from that corner
    a, s0 = mid - T.CUT_GAP_MM / 2, -T.CUT_OVER_MM
    xy, w, h = ((a, s0), T.CUT_GAP_MM, across - s0) if axis == "x" else ((s0, a), across - s0, T.CUT_GAP_MM)
    ax.add_patch(Rectangle((xy[0] * T.MM, xy[1] * T.MM), w * T.MM, h * T.MM, color=T.BG, lw=0, transform=tr, zorder=6.5, clip_on=False))
    dots = mid + np.array([-1, 0, 1]) * T.CUT_DOT_PITCH_MM
    xs, ys = (dots, np.zeros(3)) if axis == "x" else (np.zeros(3), dots)
    ax.plot(xs * T.MM, ys * T.MM, ls="none", marker="o", ms=T.CUT_DOT_PT, mew=0, color=T.INK3, transform=tr, zorder=6.6, clip_on=False)
    ax.fk_mark = {**getattr(ax, "fk_mark", {}), axis: (mid, tr)}


def bridge(ax: Axes, axis: str, at: float, width: float, color: str) -> None:
    """A bar through the cut mark stays one bar: across the gap it runs on in a pale tint of its colour and carries the same
    three dots in its own colour. `at` and `width` are the bar's centre and width across, in data units."""
    mid, tr = ax.fk_mark[axis]
    btr = blended_transform_factory(tr, ax.transData) if axis == "x" else blended_transform_factory(ax.transData, tr)
    g = T.CUT_GAP_MM * T.MM
    a = (mid - T.CUT_GAP_MM / 2) * T.MM
    xy, w, h = ((a, at - width / 2), g, width) if axis == "x" else ((at - width / 2, a), width, g)
    pale = 1 - T.CUT_TINT * (1 - np.array(to_rgb(color)))
    ax.add_patch(Rectangle(xy, w, h, color=pale, lw=0, transform=btr, zorder=6.55, clip_on=False))
    d = (mid + np.array([-1, 0, 1]) * T.CUT_DOT_PITCH_MM) * T.MM
    xs, ys = (d, np.full(3, at)) if axis == "x" else (np.full(3, at), d)
    ax.plot(xs, ys, ls="none", marker="o", ms=T.CUT_DOT_PT, mew=0, color=color, transform=btr, zorder=6.6, clip_on=False)
    note(ax.figure, "In bars, the left-out stretch is pale with the same three dots.")


def note(fig: Figure, text: str) -> None:
    """A sentence the caption must carry; save appends it once."""
    fig.fk_notes = list(dict.fromkeys(getattr(fig, "fk_notes", []) + [text]))


def watch(ax: Axes, axis: str, rows) -> None:
    """Remember estimates (series, positions) in axis coordinates, for check_hidden at save time."""
    ax.fk_axis = axis
    ax.fk_rows = getattr(ax, "fk_rows", []) + [np.asarray(r, float) for r in np.atleast_2d(rows)]


def flat_ok(ax: Axes) -> None:
    """The claim of this panel is 'no difference': accept estimates that look equal."""
    ax.fk_flat = True


def check_hidden(fig: Figure) -> list:
    """Panels whose compared estimates differ by less than MIN_DIFF_MM on paper."""
    bad = []
    for ax in fig.axes:
        rows = getattr(ax, "fk_rows", [])
        if len(rows) < 2 or getattr(ax, "fk_flat", False) or len({r.shape for r in rows}) > 1:
            continue
        mm = np.ptp(np.stack(rows), axis=0).max() * mm_per_unit(ax)[0 if ax.fk_axis == "x" else 1]
        if mm < T.MIN_DIFF_MM:
            bad.append(f"estimates differ by {mm:.1f} mm on paper (< {T.MIN_DIFF_MM} mm), readers see no difference. Fix: brk= on bars, "
                       "zoom.zoomed on points, or plot the paired difference; zoom.flat_ok(ax) only if 'no difference' is the claim")
    return bad
