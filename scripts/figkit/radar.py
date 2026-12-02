"""Radar (profile) chart: round rings on one scale, the centre value named, intervals as bands, the subject read at each spoke."""

from __future__ import annotations

import numpy as np
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.patches import Circle

from figkit import layout
from figkit import tokens as T
from figkit.text import halo, num
from figkit.zoom import note


def radar(fig: Figure, centre: tuple, radius: float, labels: list, series: list, est: np.ndarray, lo: np.ndarray, hi: np.ndarray,
          rlim: tuple, step: float, fmt: str = "{:.1f}") -> Axes:
    """centre (x, y) and radius in mm from the top-left. est/lo/hi are (series, metrics), all in one unit, higher is better.
    rlim[0] is the value at the centre disc and may exceed zero. Pair with a difference panel; shape and area are not data."""
    S, K = len(series), len(labels)
    assert 5 <= K <= 8, f"{K} spokes vs expected 5 to 8; use hbars or a forest panel instead"
    assert S <= 3, f"{S} series vs expected at most 3; use small multiples"
    assert est.shape == lo.shape == hi.shape == (S, K), f"est {est.shape}, lo {lo.shape}, hi {hi.shape} vs expected ({S}, {K})"
    assert rlim[0] <= lo.min() and hi.max() <= rlim[1], f"data {lo.min()} to {hi.max()} vs expected inside rlim {rlim}"
    ax = layout.axes_mm(fig, centre[0] - radius, centre[1] - radius, 2 * radius, 2 * radius)
    ax.set_xlim(-1, 1)
    ax.set_ylim(-1, 1)
    ax.axis("off")
    rad = lambda v: T.RADAR_HOLE + (1 - T.RADAR_HOLE) * (v - rlim[0]) / (rlim[1] - rlim[0])  # noqa: E731
    theta = np.pi / 2 - 2 * np.pi * np.arange(K) / K
    u = np.stack([np.cos(theta), np.sin(theta)], 1)  # (K, 2) along each spoke
    ticks = np.arange(rlim[0], rlim[1] + step / 2, step)
    _grid(ax, u, ticks, rad(ticks))
    _ring_values(ax, ticks[1:], rad(ticks[1:]), rad(est), T.PT_MM / radius)
    ring = np.r_[np.arange(K), 0]
    for i in reversed(range(S)):
        ser, color, z = series[i], series[i].line or series[i].color, 3 + (S - i)
        p, outer, inner = (rad(v[i])[:, None] * u for v in (est, hi, lo))
        ax.fill(*np.concatenate([outer[ring], inner[ring][::-1]]).T, color=ser.color, alpha=T.RADAR_BAND if ser.strong else T.RADAR_BAND_OTHER, lw=0, zorder=2)
        if ser.strong:
            ax.fill(*p.T, color=ser.color, alpha=T.RADAR_FILL, lw=0, zorder=1.8)
        ax.plot(*p[ring].T, color=color, lw=T.RADAR_LW if ser.strong else T.LW_DATA, ls=ser.dash or "-", solid_joinstyle="round", zorder=z)
        ax.plot(*p.T, ls="none", marker=ser.marker, ms=T.RADAR_MARKER if ser.strong else T.MARKER_PT, color=ser.color, mec="white",
                mew=0.9 if ser.strong else 0.5, zorder=z + 0.2, clip_on=False)
    strong = [i for i, ser in enumerate(series) if ser.strong]
    for k in range(K):
        _spoke_label(ax, u[k], labels[k], num(est[strong[0], k], fmt) if strong else "")
    if rlim[0] > 0:
        note(fig, f"The radar centre is {rlim[0]:g}, not zero.")
    return ax


def _grid(ax: Axes, u: np.ndarray, ticks: np.ndarray, radii: np.ndarray) -> None:
    """Round rings, fine dotted spokes, and a centre disc that says which value it is."""
    for r in radii[1:]:
        ax.add_patch(Circle((0, 0), r, facecolor="none", edgecolor=T.RULE, lw=T.LW_SPINE if r == radii[-1] else T.LW_GRID, zorder=0, clip_on=False))
    for v in u:
        ax.plot(*np.outer([T.RADAR_HOLE, 1], v).T, color=T.INK3, lw=T.LW_GRID, ls=(0, (1, 2.4)), zorder=1)
    ax.add_patch(Circle((0, 0), T.RADAR_HOLE, facecolor=T.BG, edgecolor=T.INK3, lw=T.LW_SPINE, zorder=1.5))
    ax.text(0, 0, num(ticks[0], "{:g}"), fontsize=T.PT_NOTE, color=T.INK2, ha="center", va="center", zorder=9)


def _spoke_label(ax: Axes, v: np.ndarray, name: str, value: str) -> None:
    """Metric name over the subject's value, set outside the rim."""
    c, s = v
    ha = "center" if abs(c) < 0.2 else ("left" if c > 0 else "right")
    line, gap = T.LINE / T.PT_MM, 5.0  # pt
    base = gap + line if s > 0.8 else (-gap - 5.0 if s < -0.8 else 1.0 + 3.0 * s)  # baseline of the name, pt from the rim point
    for text, dy, kw in ((name, 0.0, dict(color=T.INK)), (value, -line, dict(color=T.ACCENT, fontweight="bold"))):
        if text:
            ax.annotate(text, tuple(v), xytext=(gap * c, base + dy), textcoords="offset points", ha=ha, va="baseline", fontsize=T.PT_HEAD, **kw)


def _ring_values(ax: Axes, ticks: np.ndarray, radii: np.ndarray, data: np.ndarray, pt: float) -> None:
    """Number the rings on the one gap between two spokes where most numbers stay clear of the data lines."""
    K = data.shape[1]
    theta = np.pi / 2 - 2 * np.pi * np.arange(K) / K
    u = np.stack([np.cos(theta), np.sin(theta)], 1)
    best = ([], 0)
    for j in range(K - 1, -1, -1):  # gap j lies between spoke j and the next; start left of the top spoke
        k = (j + 1) % K
        mid = (u[j] + u[k]) / 2
        edge = 2 * data[:, j] * data[:, k] * np.cos(np.pi / K) / (data[:, j] + data[:, k])  # radius where each data line crosses mid-gap
        clear = [t for t, r in zip(ticks, radii) if np.abs(edge - r).min() > 4.5 * pt]
        if len(clear) > len(best[0]):
            best = (clear, j)
    mid = (u[best[1]] + u[(best[1] + 1) % K]) / 2
    for t, r in zip(ticks, radii):
        if t in best[0]:
            ax.text(*(r * mid / np.linalg.norm(mid)), num(t, "{:g}"), fontsize=T.PT_NOTE, color=T.INK2, ha="center", va="center", path_effects=halo(), zorder=9)
