"""Heatmaps with fixed cell size and printed values, colour bars, and agreement scatter."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.cm import ScalarMappable
from matplotlib.colors import Colormap, Normalize, to_hex
from matplotlib.patches import Rectangle

from figkit import tokens as T
from figkit.color import SEQUENTIAL, ink_on
from figkit.layout import mm_per_unit
from figkit.lines import reference
from figkit.text import num


def size_mm(rows: int, cols: int) -> tuple:
    """(width, height) of a matrix axes: pass to layout.axes_mm so every matrix has the same cell."""
    return cols * T.CELL_MM, rows * T.CELL_MM


def matrix(ax: Axes, m: np.ndarray, rows: list, cols: list, vmax: float, cmap: Colormap = SEQUENTIAL, vmin: float = 0.0,
           fmt: str = "{:.0f}", counts: np.ndarray | None = None) -> Normalize:
    """Values printed in every cell (so no colour bar); row n in the right margin. Column labels on top."""
    R, C = m.shape
    assert (R, C) == (len(rows), len(cols)), f"matrix {m.shape} vs labels ({len(rows)}, {len(cols)})"
    norm = Normalize(vmin, vmax)
    ax.set_xlim(-0.5, C - 0.5)
    ax.set_ylim(R - 0.5, -0.5)
    ux, uy = mm_per_unit(ax)
    gx, gy = T.CELL_SPACE / ux, T.CELL_SPACE / uy
    for r in range(R):
        for c in range(C):
            fill = to_hex(cmap(norm(m[r, c])))
            ax.add_patch(Rectangle((c - 0.5 + gx / 2, r - 0.5 + gy / 2), 1 - gx, 1 - gy, color=fill, lw=0))
            ax.text(c, r, num(m[r, c], fmt), ha="center", va="center", fontsize=T.PT_BODY, color=ink_on(fill))
        if counts is not None:
            ax.annotate(f"n = {counts[r]:,}", (C - 0.5, r), xytext=(4, 0), textcoords="offset points", va="center",
                        fontsize=T.PT_NOTE, color=T.INK2, annotation_clip=False)
    ax.set_xticks(range(C), cols)
    ax.set_yticks(range(R), rows)
    ax.xaxis.set_label_position("top")
    ax.tick_params(axis="both", length=0, labelcolor=T.INK, top=False, bottom=False, labeltop=True, labelbottom=False)
    for side in ax.spines.values():
        side.set_visible(False)
    return norm


def colorbar(cax: Axes, cmap: Colormap, norm: Normalize, ticks: list, label: str) -> None:
    """Thin horizontal bar, 1.6 mm tall by convention, on its own axes."""
    cb = cax.figure.colorbar(ScalarMappable(norm=norm, cmap=cmap), cax=cax, orientation="horizontal")
    cb.outline.set_linewidth(0)
    cb.set_ticks(ticks)
    cax.tick_params(labelsize=T.PT_NOTE, length=1.5, color=T.RULE, labelcolor=T.INK2, pad=1.2)
    cb.set_label(label, fontsize=T.PT_NOTE, color=T.INK2, labelpad=1.5)


def agreement(ax: Axes, x: np.ndarray, y: np.ndarray, s, lim: tuple, log: bool = False) -> None:
    """Paired measurements on equal axes with the identity line."""
    if log:
        ax.set_xscale("log")
        ax.set_yscale("log")
    ax.set_xlim(*lim)
    ax.set_ylim(*lim)
    ax.set_box_aspect(1)
    ax.set_anchor("NW")
    reference(ax, "identity")
    ax.scatter(x, y, s=T.DOT_PT ** 2 * 1.6, color=s.color, alpha=T.DOT_ALPHA, lw=0, zorder=3)
