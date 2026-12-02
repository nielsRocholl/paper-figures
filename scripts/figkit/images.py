"""Medical image tiles: fixed windows, true pixel aspect, contour roles, scale bar, tile grid."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure

from figkit import tokens as T
from figkit.layout import axes_mm, mm_per_unit
from figkit.text import halo

WINDOWS = {"abdomen": (400, 40), "liver": (160, 60), "lung": (1500, -600), "mediastinum": (350, 50), "bone": (1800, 400), "brain": (80, 40)}  # CT (width, level) HU
SHADOW = "#000000"


def window(img: np.ndarray, name: str) -> np.ndarray:
    """CT in HU -> 0..1 with a named window. State the window in the caption."""
    assert name in WINDOWS, f"window {name!r} vs expected one of {sorted(WINDOWS)}"
    w, level = WINDOWS[name]
    return np.clip((img - (level - w / 2)) / w, 0, 1)


def percentile_window(img: np.ndarray, lo: float = 0.5, hi: float = 99.5) -> np.ndarray:
    """MRI and other uncalibrated intensities."""
    a, b = np.percentile(img, [lo, hi])
    return np.clip((img - a) / max(b - a, 1e-9), 0, 1)


def tiles(fig: Figure, left: float, top: float, rows: int, cols: int, tile: float, tile_h: float | None = None) -> np.ndarray:
    """(rows, cols) axes of tile x tile_h mm separated by TILE_SPACE."""
    th = tile_h or tile
    return np.array([[axes_mm(fig, left + c * (tile + T.TILE_SPACE), top + r * (th + T.TILE_SPACE), tile, th)
                      for c in range(cols)] for r in range(rows)])


def show(ax: Axes, img01: np.ndarray, spacing: tuple) -> None:
    """Windowed 2-D slice with physical aspect from spacing (row_mm, col_mm); no resampling of intensities."""
    ax.imshow(img01, cmap="gray", vmin=0, vmax=1, aspect=spacing[0] / spacing[1], interpolation="none")
    ax.set_axis_off()


def contour(ax: Axes, mask: np.ndarray, role: str) -> None:
    """Outline of a binary mask: role in tokens.OVERLAY. A dark under-stroke keeps it visible on bright tissue."""
    assert role in T.OVERLAY, f"role {role!r} vs expected one of {sorted(T.OVERLAY)}"
    color, dash = T.OVERLAY[role]
    big = np.kron(np.pad(mask.astype(float), 1), np.ones((4, 4)))  # upsample: contour follows pixel edges
    xs = (np.arange(big.shape[1]) + 0.5) / 4 - 1.5
    ys = (np.arange(big.shape[0]) + 0.5) / 4 - 1.5
    ax.contour(xs, ys, big, levels=[0.5], colors=SHADOW, linewidths=1.6, alpha=0.6)
    ax.contour(xs, ys, big, levels=[0.5], colors=color, linewidths=0.8, linestyles=[dash or "solid"])
    ax.set_xlim(-0.5, mask.shape[1] - 0.5)
    ax.set_ylim(mask.shape[0] - 0.5, -0.5)


def scalebar(ax: Axes, col_mm: float, length_mm: float = 20.0) -> None:
    """White bar bottom-left, 1.5 mm in from the tile edge on paper. Required on the first tile of each row or scale."""
    ux, uy = mm_per_unit(ax)
    x0 = ax.get_xlim()[0] + 1.5 / ux
    y0 = ax.get_ylim()[0] - 1.5 / uy
    ax.plot([x0, x0 + length_mm / col_mm], [y0, y0], color="white", lw=1.4, solid_capstyle="butt", path_effects=halo(2.4, SHADOW))
    ax.text(x0, y0 - 0.8 / uy, f"{length_mm:g} mm", color="white", fontsize=T.PT_NOTE, ha="left", va="bottom", path_effects=halo(1.4, SHADOW))


def tag(ax: Axes, text: str) -> None:
    """Short per-tile readout (metric, timepoint) top-left."""
    ax.annotate(text, (0, 1), xycoords="axes fraction", xytext=(1.2 / T.PT_MM, -1.2 / T.PT_MM), textcoords="offset points", ha="left", va="top",
                fontsize=T.PT_NOTE, color="white", path_effects=halo(1.4, SHADOW))
