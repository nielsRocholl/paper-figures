"""Pages and panels placed in mm from the top-left corner. No tight_layout: the designer owns every gutter."""

from __future__ import annotations

import matplotlib.pyplot as plt
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Rectangle
from matplotlib.text import Text

from figkit import theme
from figkit import tokens as T

CAP = 0.72  # cap height in em


def figure(width: str, height_mm: float, venue: str = "default") -> Figure:
    v = theme.apply(venue)
    assert width in v.widths, f"width {width!r} vs expected one of {sorted(v.widths)} for venue {venue!r}"
    fig = plt.figure(figsize=(v.widths[width] * T.MM, height_mm * T.MM))
    fig.venue, fig.letters = v, []
    return fig


def page(fig: Figure) -> tuple:
    return fig.get_figwidth() / T.MM, fig.get_figheight() / T.MM


def text_mm(fig: Figure, s: str, size: float = T.PT_BODY, weight: str = "normal") -> float:
    """Rendered width of a (possibly multi-line) string."""
    t = Text(0, 0, s, fontsize=size, fontweight=weight, figure=fig)
    return t.get_window_extent(fig.canvas.get_renderer()).width / fig.dpi / T.MM


def label_w(fig: Figure, labels: list) -> float:
    """axis_w for a panel whose y axis carries these category names."""
    return max(text_mm(fig, s) for s in labels) + 2 * T.LABEL_SPACE


def columns(fig: Figure, ratios, gutter: float = T.COL_GUTTER) -> list:
    """(left, width) of each panel cell across the page; `ratios` is a count or relative widths."""
    r = [1] * ratios if isinstance(ratios, int) else list(ratios)
    free = page(fig)[0] - 2 * T.MARGIN - gutter * (len(r) - 1)
    cells, x = [], T.MARGIN
    for k in r:
        cells.append((x, free * k / sum(r)))
        x += free * k / sum(r) + gutter
    return cells


def head_mm(sub: bool = False, values: bool = False, key: bool = False) -> float:
    """Cell top to plot area. Use the same flags for every panel of a row so plot tops align."""
    return T.PT_LETTER * CAP * T.PT_MM + T.LINE * (sub + values + key) + T.HEAD_GAP


def foot_mm(xlabel: bool = True) -> float:
    return T.FOOT_LABEL if xlabel else T.FOOT_TICKS


def axes_mm(fig: Figure, left: float, top: float, width: float, height: float) -> Axes:
    W, H = page(fig)
    assert width > 0 and height > 0 and left >= -1e-6 and top >= -1e-6 and left + width <= W + 1e-6 and top + height <= H + 1e-6, \
        f"axes ({left:.1f}, {top:.1f}, {width:.1f}, {height:.1f}) mm vs page {W:.0f} x {H:.0f} mm; raise the page height or shrink the panel"
    return fig.add_axes((left / W, 1 - (top + height) / H, width / W, height / H))


def text_at(fig: Figure, x: float, y: float, s: str, size: float = T.PT_BODY, **kw) -> Text:
    """Text with its baseline at (x, y) mm from the top-left corner."""
    W, H = page(fig)
    return fig.text(x / W, 1 - y / H, s, fontsize=size, va=kw.pop("va", "baseline"), ha=kw.pop("ha", "left"), **kw)


def heading(fig: Figure, left: float, top: float, letter: str = "", title: str = "", sub: str = "") -> None:
    """'a  Heading' with an optional grey second line (cohort, n). Same offsets in every figure."""
    base = top + T.PT_LETTER * CAP * T.PT_MM
    x = left
    if letter:
        s = letter.upper() if fig.venue.letter_upper else letter.lower()
        text_at(fig, x, base, s, T.PT_LETTER, fontweight="bold")
        fig.letters.append(letter.lower())
        x += text_mm(fig, s, T.PT_LETTER, "bold") + T.LETTER_GAP
    if title:
        text_at(fig, x, base, title, T.PT_HEAD)
    if sub:
        text_at(fig, x, base + T.LINE, sub, T.PT_NOTE, color=T.INK2)


def band(fig: Figure, top: float, title: str, sub: str = "") -> None:
    """Soft header across the page over a block of rows shared by all panels; it lies over their gridlines."""
    W, H = page(fig)
    fig.add_artist(Rectangle((T.MARGIN / W, 1 - (top + T.GROUP_BAND) / H), (W - 2 * T.MARGIN) / W, T.GROUP_BAND / H,
                             transform=fig.transFigure, color=T.FAINT, lw=0, zorder=1))
    y, x = top + T.GROUP_BAND / 2, T.MARGIN + T.LABEL_SPACE
    text_at(fig, x, y, title, T.PT_HEAD, va="center", zorder=3)
    text_at(fig, x + text_mm(fig, title, T.PT_HEAD) + T.LEGEND_SPACE, y, sub, T.PT_NOTE, va="center", color=T.INK2, zorder=3)


def panel(fig: Figure, cell: tuple, top: float, height: float, letter: str = "", title: str = "", sub: str = "",
          axis_w: float = T.AXIS_W, right_w: float = 0.0, head: float | None = None) -> Axes:
    """Heading plus axes inside cell (left, width). `height` is the plot area; the cell adds head_mm and foot_mm."""
    left, width = cell
    heading(fig, left, top, letter, title, sub)
    return axes_mm(fig, left + axis_w, top + (head_mm(bool(sub)) if head is None else head), width - axis_w - right_w, height)


def mm_per_unit(ax: Axes) -> tuple:
    """mm per data unit along x and y (set limits first)."""
    bb = ax.get_window_extent()
    (x0, x1), (y0, y1) = ax.get_xlim(), ax.get_ylim()
    return bb.width / ax.figure.dpi / T.MM / abs(x1 - x0), bb.height / ax.figure.dpi / T.MM / abs(y1 - y0)
