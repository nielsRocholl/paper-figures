"""Text on data: number format, halo, value labels, direct line-end labels that never collide."""

from __future__ import annotations

import numpy as np
from matplotlib import patheffects
from matplotlib.axes import Axes

from figkit import tokens as T


def halo(width: float = T.HALO_PT, color: str = "white") -> list:
    return [patheffects.withStroke(linewidth=width, foreground=color), patheffects.Normal()]


def num(v: float, fmt: str = "{:.1f}", signed: bool = False) -> str:
    """True minus (U+2212), never '-0.0', optional explicit plus."""
    s = fmt.format(v)
    zero = float(s.replace(",", "")) == 0
    s = s.lstrip("-") if zero else s.replace("-", "−")
    return "+" + s if signed and v > 0 and not zero else s


def interval(est: float, lo: float, hi: float, fmt: str = "{:.1f}", signed: bool = False) -> str:
    """'est (lo to hi)': 'to' stays readable with negative bounds."""
    return f"{num(est, fmt, signed)} ({num(lo, fmt)} to {num(hi, fmt)})"


def note(ax: Axes, x: float, y: float, text: str, coords: str = "axes", **kw) -> None:
    kw = {"fontsize": T.PT_NOTE, "color": T.INK2, **kw}
    ax.text(x, y, text, transform=ax.transAxes if coords == "axes" else ax.transData, **kw)


def value_label(ax: Axes, x: float, y: float, text: str, strong: bool = False) -> None:
    ax.annotate(text, (x, y), xytext=(0, T.LABEL_SPACE / T.PT_MM), textcoords="offset points", ha="center", va="bottom",
                fontsize=T.PT_BODY, color=T.INK, fontweight="bold" if strong else "normal", annotation_clip=False)


def spread(y: np.ndarray, gap: float) -> np.ndarray:
    """Move positions so neighbours are >= gap apart, keeping order and each cluster's mean."""
    order = np.argsort(y)
    ys = np.asarray(y, float)[order]
    groups = [[i] for i in range(len(ys))]
    centre = list(ys)
    k = 0
    while k < len(groups) - 1:
        if centre[k + 1] - centre[k] < (len(groups[k]) + len(groups[k + 1])) * gap / 2:
            groups[k] += groups.pop(k + 1)
            centre.pop(k + 1)
            centre[k] = float(np.mean(ys[groups[k]]))
            k = 0
        else:
            k += 1
    out = np.empty(len(ys))
    for g, c in zip(groups, centre):
        out[order[g]] = c + (np.arange(len(g)) - (len(g) - 1) / 2) * gap
    return out


def end_labels(ax: Axes, x: float, ys: list, series: list) -> None:
    """Name each line right of its last point, instead of a legend. x is the last data x; dodged points are cleared."""
    pts = np.array([ax.transData.transform((x, y))[1] for y in ys]) * 72 / ax.figure.dpi
    for y, old, new, s in zip(ys, pts, spread(pts, T.PT_BODY * 1.25), series):
        ax.annotate(s.name, (x, y), xytext=(getattr(ax, "fk_reach", 0) + T.LABEL_SPACE / T.PT_MM + 2, new - old), textcoords="offset points", ha="left", va="center",
                    fontsize=T.PT_BODY, color=T.ACCENT if s.strong else T.INK2, fontweight="bold" if s.strong else "normal", annotation_clip=False,
                    arrowprops=dict(arrowstyle="-", lw=0.5, color=T.RULE, shrinkA=0.5, shrinkB=1.5) if abs(new - old) > 3 else None)
