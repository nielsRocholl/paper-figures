"""Bars with fixed widths in mm. Every bar of a measured quantity takes an interval; bars start at zero."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.patches import Rectangle

from figkit import tokens as T
from figkit.color import ink_on
from figkit.layout import mm_per_unit
from figkit.text import interval, num, value_label
from figkit.zoom import bridge, cut, watch


def whisker(ax: Axes, at: float, lo: float, hi: float, color: str = T.WHISKER, horizontal: bool = False, transform=None, z: float = 5, ls: str | tuple = "-") -> None:
    """The one interval glyph of the language: fine line and short caps with a hairline white edge, clear on any fill and over dots. `ls` dashes the line only (the caps stay solid)."""
    tr = transform if transform is not None else ax.transData
    xs, ys = ([lo, hi], [at, at]) if horizontal else ([at, at], [lo, hi])
    for c, rim, dz in (("white", T.WHISKER_EDGE, 0.0), (color, 0.0, 0.1)):  # whole edge first, so it never cuts the ink
        ax.plot(xs, ys, color=c, lw=T.LW_WHISKER + rim, ls=ls if not rim else "-", solid_capstyle="butt", transform=tr, zorder=z + dz)
        ax.plot(xs, ys, ls="none", marker="|" if horizontal else "_", ms=T.CAP_PT + rim, mew=T.LW_WHISKER + rim, color=c, transform=tr, zorder=z + dz)


def jitter(v: np.ndarray) -> np.ndarray:
    """Deterministic spread in -0.5..0.5: golden-ratio sequence over value rank."""
    return (np.argsort(np.argsort(v)) * 0.6180339887) % 1.0 - 0.5


def bars(ax: Axes, groups: list, series: list, est: np.ndarray, lo: np.ndarray, hi: np.ndarray, ylim: tuple,
         points: list | None = None, values: bool = True, fmt: str = "{:.1f}", brk: float | None = None) -> np.ndarray:
    """Grouped vertical bars, est/lo/hi shaped (series, groups). points[s][g]: per-unit values drawn as dots.
    Value labels form one row above the plot area (reserve it with layout.head_mm(values=True)). Returns bar centres.
    Scores in a narrow band: brk=85 cuts 0..85 out behind the cut mark and sets the ticks (do not call axis.scale on y)."""
    S, G = len(series), len(groups)
    assert est.shape == lo.shape == hi.shape == (S, G), f"est {est.shape}, lo {lo.shape}, hi {hi.shape} vs expected ({S}, {G})"
    assert ylim[0] == 0, f"ylim {ylim} vs expected a zero start: truncated bars mislead (use brk= or lines.points)"
    assert brk is None or (points is None and lo.min() >= brk), f"brk {brk} vs expected no points and every interval above it (lowest {lo.min()})"
    ax.set_xlim(-0.5, G - 0.5)
    ax.set_ylim(*ylim)
    base = cut(ax, "y", (brk, ylim[1])) if brk else 0.0
    unit = mm_per_unit(ax)[0]
    need = S * T.BAR_W + (S - 1) * T.BAR_SPACE + T.GROUP_SPACE
    assert need <= unit + 1e-6, f"group needs {need:.1f} mm vs {unit:.1f} mm available; widen the panel or use fewer groups"
    w, step = T.BAR_W / unit, (T.BAR_W + T.BAR_SPACE) / unit
    xs = np.arange(G)[None, :] + (np.arange(S)[:, None] - (S - 1) / 2) * step
    for s, ser in enumerate(series):
        for g in range(G):
            ax.add_patch(Rectangle((xs[s, g] - w / 2, base), w, est[s, g] - base, color=ser.color, lw=0, zorder=2))
            if brk:
                bridge(ax, "y", xs[s, g], w, ser.color)
            if points is not None and len(points[s][g]):
                p = np.asarray(points[s][g], float)
                u = jitter(p)  # two side strips; the middle stays free for the whisker
                half = T.BAR_W / 2 - T.DOT_PT_BAR * T.PT_MM  # dots stay inside the bar: an in-bar dot is invisible on white
                off = np.where(u < 0, -1, 1) * (T.DOT_CLEAR + 2 * np.abs(u) * (half - T.DOT_CLEAR)) / unit
                ax.scatter(xs[s, g] + off, p, s=T.DOT_PT_BAR ** 2, c=np.where(p < est[s, g], ink_on(ser.color), T.INK),
                           alpha=T.DOT_ALPHA_BAR, lw=0, zorder=3, clip_on=False)
            whisker(ax, xs[s, g], lo[s, g], hi[s, g])
            if values:
                value_label(ax, xs[s, g], ylim[1], num(est[s, g], fmt), ser.strong)
    ax.set_xticks(range(G), groups)
    ax.tick_params(axis="x", length=0, labelcolor=T.INK)
    ax.yaxis.grid(True)
    watch(ax, "y", est)
    return xs


def hbars(ax: Axes, labels: list, colors: list, est: np.ndarray, lo: np.ndarray, hi: np.ndarray, xlim: tuple, fmt: str = "{:.1f}",
          brk: float | None = None) -> None:
    """One horizontal bar per row on a grey track, its interval on a thin rail below, 'est (lo to hi)' in a right-hand
    column (reserve it with panel(right_w=...)). Plot height should be len(labels) * HBAR_PITCH.
    Scores in a narrow band: brk=85 cuts 0..85 out behind one cut mark through all rows and sets the ticks."""
    n = len(labels)
    assert est.shape == lo.shape == hi.shape == (n,), f"est {est.shape}, lo {lo.shape}, hi {hi.shape} vs expected ({n},)"
    assert xlim[0] == 0, f"xlim {xlim} vs expected a zero start"
    assert brk is None or lo.min() >= brk, f"brk {brk} vs expected every interval above it (lowest {lo.min()})"
    ax.set_xlim(*xlim)
    ax.set_ylim(n - 0.5, -0.5)
    base = cut(ax, "x", (brk, xlim[1]), grid=False) if brk else 0.0
    uy = mm_per_unit(ax)[1]
    h, drop = T.HBAR_H / uy, T.RAIL_DROP / uy
    for i in range(n):
        y = i - drop / 2  # centre of the bar; bar + rail are centred on the row
        ax.add_patch(Rectangle((base, y - h / 2), xlim[1] - base, h, color=T.TRACK, lw=0, zorder=1))
        ax.add_patch(Rectangle((base, y - h / 2), est[i] - base, h, color=colors[i], lw=0, zorder=2))
        if brk:
            bridge(ax, "x", y, h, colors[i])
        rail = y + h / 2 + drop
        ax.plot((base, xlim[1]), [rail, rail], color=T.TRACK, lw=T.LW_RAIL, solid_capstyle="butt", clip_on=False)
        whisker(ax, rail, lo[i], hi[i], horizontal=True)
        ax.annotate(interval(est[i], lo[i], hi[i], fmt), (1, i), xycoords=("axes fraction", "data"), xytext=(T.LABEL_SPACE / T.PT_MM + 2, 0),
                    textcoords="offset points", ha="left", va="center", fontsize=T.PT_NOTE, color=T.INK2, annotation_clip=False)
    ax.set_yticks(np.arange(n) - drop / 2, labels)
    ax.tick_params(axis="y", length=0, labelcolor=T.INK)
    ax.spines["left"].set_visible(False)
    watch(ax, "x", est[:, None])


def stacked(ax: Axes, rows: list, counts: np.ndarray, series: list, min_label_mm: float = 5.0) -> None:
    """100% bars from counts (rows, classes); percent inside segments, n at the row end. Key: axis.legend above."""
    R, K = counts.shape
    assert (R, K) == (len(rows), len(series)), f"counts {counts.shape} vs expected ({len(rows)}, {len(series)})"
    ax.set_xlim(0, 100)
    ax.set_ylim(R - 0.5, -0.5)
    ux, uy = mm_per_unit(ax)
    h = T.HBAR_H * 1.5 / uy
    for r in range(R):
        left = 0.0
        for k, ser in enumerate(series):
            v = 100 * counts[r, k] / counts[r].sum()
            ax.add_patch(Rectangle((left, r - h / 2), v, h, facecolor=ser.color, edgecolor="white", lw=0.8, zorder=2))
            if v * ux >= min_label_mm:
                ax.text(left + v / 2, r, num(v, "{:.0f}"), ha="center", va="center", fontsize=T.PT_NOTE, color=ink_on(ser.color), zorder=3)
            left += v
        ax.annotate(f"n = {counts[r].sum():,.0f}", (100, r), xytext=(4, 0), textcoords="offset points", va="center",
                    fontsize=T.PT_NOTE, color=T.INK2, annotation_clip=False)
    ax.set_yticks(range(R), rows)
    ax.tick_params(axis="y", length=0, labelcolor=T.INK)
    ax.spines["left"].set_visible(False)


def vstacked(ax: Axes, x, parts, colors: list, lo=None, hi=None) -> None:
    """One vertical bar per x on a 0-100% track: parts (bars, k) in percent stack from zero in `colors`; lo..hi, if given, is the
    interval of the first boundary and sits on the bar there. For shares followed across an ordered condition. Set limits first."""
    x, parts = np.asarray(x, float), np.asarray(parts, float)
    n = len(x)
    assert parts.shape == (n, len(colors)), f"bars {n} vs parts {parts.shape} for {len(colors)} colours"
    assert (lo is None) == (hi is None) and (lo is None or len(lo) == len(hi) == n), f"bars {n} vs lo {lo}, hi {hi}: expected both or neither"
    assert (parts >= 0).all() and parts.sum(1).max() <= 100 + 1e-9, f"parts {parts.tolist()} vs expected shares summing to at most 100"
    w = T.BAR_W / mm_per_unit(ax)[0]
    for i in range(n):
        ax.add_patch(Rectangle((x[i] - w / 2, 0), w, 100, color=T.TRACK, lw=0, zorder=1))
        low = 0.0
        for v, color in zip(parts[i], colors):
            ax.add_patch(Rectangle((x[i] - w / 2, low), w, v, color=color, lw=0, zorder=2))
            low += v
        if lo is not None:
            drawn = len(ax.lines)
            whisker(ax, x[i], lo[i], hi[i])
            for line in ax.lines[drawn:]:
                line.set_clip_on(False)  # caps at 0 and 100 stay whole


def filled(ax: Axes, y, parts, colors: list, lo=None, hi=None, labels: list | None = None) -> None:
    """One bar per row on a 0-100% track: parts (rows, k) in percent stack from zero in `colors`; lo..hi, if given, is the interval of
    one boundary, usually the total, and sits on the bar there; `labels` stand right of the track. For shares read one row at a time
    (how full, and of what); where rows compete use hbars. Without lo/hi the interval of the estimate belongs in a panel beside it
    (forest.dots). Set ylim first (rows sit at `y`); sets xlim, axis off."""
    y, parts = np.asarray(y, float), np.asarray(parts, float)
    n = len(y)
    labels = [""] * n if labels is None else labels
    assert parts.shape == (n, len(colors)) and len(labels) == n, f"rows {n} vs parts {parts.shape}, labels {len(labels)}"
    assert (lo is None) == (hi is None) and (lo is None or len(lo) == len(hi) == n), f"rows {n} vs lo {lo}, hi {hi}: expected both or neither"
    assert (parts >= 0).all() and parts.sum(1).max() <= 100 + 1e-9, f"parts {parts.tolist()} vs expected shares summing to at most 100"
    ax.set_xlim(0, 100)
    h = T.HBAR_H / mm_per_unit(ax)[1]
    for i in range(n):
        ax.add_patch(Rectangle((0, y[i] - h / 2), 100, h, color=T.TRACK, lw=0, zorder=1))
        left = 0.0
        for v, color in zip(parts[i], colors):
            ax.add_patch(Rectangle((left, y[i] - h / 2), v, h, color=color, lw=0, zorder=2))
            left += v
        if lo is not None:
            whisker(ax, y[i], lo[i], hi[i], horizontal=True)
        ax.annotate(labels[i], (100, y[i]), xytext=(T.LABEL_SPACE / T.PT_MM + 2, 0), textcoords="offset points", ha="left", va="center",
                    fontsize=T.PT_BODY, color=T.INK, annotation_clip=False)
    ax.axis("off")


def diverging(ax: Axes, y, wrong, found, total, colors: list, strong: list, label_mm: float = 5.5, bar_mm: float = T.HBAR_H * 1.5, ceil=None) -> None:
    """Counts per row from one shared zero: found on a track of all `total` true items to the right, wrong ones in T.FALSE to the
    left, both as shares of that row's total, the wrong count at its tip. Set ylim first (rows sit at `y`); sets xlim, axis off.
    `label_mm` is kept free left of the longest wrong bar for its count; `bar_mm` is the bar height (T.HBAR_H for a compact figure whose
    counts all sit outside the bars). Counts are tallies: put intervals on the rates beside it. `ceil` (counts, one per row, found <= ceil <= total):
    the most that could be found; the track past it is hatched (out of reach) behind a seam-wide gap, so the plain track left is what was missed within reach."""
    y, wrong, found, total = (np.asarray(v, float) for v in (y, wrong, found, total))
    n = len(y)
    assert wrong.shape == found.shape == total.shape == (n,) and len(colors) == len(strong) == n, f"rows {n} vs wrong {wrong.shape}, found {found.shape}, total {total.shape}"
    assert (total > 0).all() and (found <= total).all(), f"found {found} vs expected at most total {total} > 0"
    ceil = None if ceil is None else np.asarray(ceil, float)
    assert ceil is None or (ceil.shape == (n,) and (found <= ceil).all() and (ceil <= total).all()), f"ceil {ceil} vs found {found} to total {total}"
    width = ax.get_window_extent().width / ax.figure.dpi / T.MM
    reach = (wrong / total).max()
    span = (1 + reach) / (1 - label_mm / width)
    ax.set_xlim(1 - span, 1)
    ux, uy = mm_per_unit(ax)
    h, seam = bar_mm / uy, T.DIVERGE_SEAM / ux
    for i in range(n):
        low, w = y[i] - h / 2, wrong[i] / total[i]
        ax.add_patch(Rectangle((0, low), 1, h, color=T.TRACK, lw=0, zorder=1, clip_on=False))
        ax.add_patch(Rectangle((0, low), found[i] / total[i], h, color=colors[i], lw=0, zorder=2, clip_on=False))
        ax.add_patch(Rectangle((-seam - w, low), w, h, color=T.FALSE, lw=0, zorder=2))
        if ceil is not None:
            c = ceil[i] / total[i]
            ax.add_patch(Rectangle((c, low), 1 - c, h, fc=T.TRACK, ec=T.INK3, hatch=T.HATCH, lw=0, zorder=1.5, clip_on=False))
            if c < 1:  # the zero seam's gap before the hatch, so a found bar that reaches the ceiling still shows where it stops
                ax.add_patch(Rectangle((c, low), seam, h, color=T.BG, lw=0, zorder=2.5, clip_on=False))
        ax.annotate(num(wrong[i], "{:,.0f}"), (-seam - w, y[i]), xytext=(-T.LABEL_SPACE / T.PT_MM, 0), textcoords="offset points",
                    ha="right", va="center", fontsize=T.PT_BODY, color=T.INK, fontweight="bold" if strong[i] else "normal", annotation_clip=False)
    ax.axis("off")
