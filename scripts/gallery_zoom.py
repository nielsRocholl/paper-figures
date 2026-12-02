"""Gallery figures for close scores (cut bars, zoomed points, recall-precision) and the radar profile. All numbers are synthetic."""

from __future__ import annotations

import numpy as np

from figkit import axis, bars, forest, layout, lines, radar, tradeoff, zoom
from figkit import tokens as T
from figkit.export import Caption, save

METHODS = [T.ours("Ours"), T.comparator("Baseline A", 0), T.comparator("Baseline B", 1)]
SYN = "Synthetic data, layout reference only."


def fig_narrow(out: str, rng) -> dict:
    top, h = 5.0, 34.0
    head = layout.head_mm(True, values=True)
    low = top + head + h + layout.foot_mm(False) + T.ROW_GUTTER
    fig = layout.figure("double", low + head + h + layout.foot_mm() + 2)
    a, b = layout.columns(fig, 2)
    axis.legend(fig, METHODS, T.MARGIN, 1.0)

    ax = layout.panel(fig, a, top, h, "a", "Dice (%): cut bars", "n = 400 patients per cohort", right_w=2, head=head)
    est = np.array([[94.8, 93.9], [93.1, 91.8], [92.2, 90.6]])
    bars.bars(ax, ["Internal", "External"], METHODS, est, est - 0.8, est + 0.8, (0, 100), brk=85)

    ax = layout.panel(fig, b, top, h, "b", "Sensitivity (%): zoomed points", "n = 400 patients per site", axis_w=10, right_w=2, head=head)
    ys = np.array([[95.1, 94.4, 94.9], [93.6, 93.0, 92.8], [92.7, 91.6, 92.1]])
    for k, s in enumerate(METHODS):
        lines.points(ax, np.arange(3), ys[k], ys[k] - 0.7, ys[k] + 0.7, s, k, 3, join=False)
    zoom.zoomed(ax, "y", ys - 0.7, ys + 0.7)
    ax.set_xlim(-0.5, 2.5)
    ax.set_xticks(range(3), ["Site 1", "Site 2", "Site 3"])
    ax.tick_params(axis="x", length=0, labelcolor=T.INK)

    rows = ["Ours", "Ours, no prior", "Baseline A", "Baseline B", "Baseline C"]
    f1 = np.array([95.6, 94.7, 93.5, 92.8, 92.1])
    axw = layout.label_w(fig, rows)
    ax = layout.panel(fig, a, low, len(rows) * T.HBAR_PITCH, "c", "Link F1 (%): cut bars with rail", "n = 1,115 links", axis_w=axw, right_w=21, head=head)
    bars.hbars(ax, rows, [T.ACCENT, T.ACCENT_MID] + [T.INK3] * 3, f1, f1 - 0.9, f1 + 0.9, (0, 100), brk=85)

    ax = layout.panel(fig, b, low, h, "d", "Recall and precision (%): iso-F1 guides", "n = 1,115 links", axis_w=10, right_w=6, head=head)
    pts = (((95.5, 93.7, 97.2), (92.6, 89.8, 95.4)), ((96.6, 94.6, 98.2), (89.2, 86.2, 92.2)), ((91.4, 88.2, 94.2), (89.8, 86.4, 93.0)))
    zoom.zoomed(ax, "x", [p[0][1] for p in pts], [p[0][2] for p in pts], grid=False)
    zoom.zoomed(ax, "y", [p[1][1] for p in pts], [p[1][2] for p in pts], grid=False)
    r, p = pts[0][0][0], pts[0][1][0]
    tradeoff.iso_f1(ax, 2 * r * p / (r + p), strong=True)
    for level in (90, 92, 96):
        tradeoff.iso_f1(ax, level)
    for s, (x, y), off in zip(METHODS, pts, ((5, 5), (5, -5), (-5, 5))):
        tradeoff.cross(ax, x, y, s, off)
    ax.set_xlabel("Recall (%)")
    ax.set_ylabel("Precision (%)")
    return save(fig, out, "fig5_narrow_band", Caption(
        claim="Ours leads by about two points in every cohort, a gap that a plain 0 to 100 axis would hide",
        panels={"a": "mean Dice on a cut bar scale", "b": "sensitivity per site on a zoomed axis", "c": "link F1, largest first",
                "d": "recall against precision; the dashed curve is the F1 of ours"},
        n="400 patients per cohort (a), per site (b); 1,115 links (c, d)", uncertainty="95% patient bootstrap CI", test="none, descriptive", notes=SYN))


def fig_radar(out: str, rng) -> dict:
    top, radius = 5.0, 29.0
    names = ["DSC", "NSD", "Sensitivity", "Precision", "Link F1", "Volume ICC"]
    est = np.array([[86.0, 89.5, 92.4, 88.1, 94.0, 95.5], [82.5, 84.0, 91.8, 83.2, 90.1, 95.0], [79.0, 80.5, 85.5, 86.0, 84.2, 90.8]])
    head = layout.head_mm(True)
    middle = top + head + 8 + radius
    fig = layout.figure("double", middle + radius + 12)
    a, b = layout.columns(fig, [1.05, 1.0])
    axis.legend(fig, METHODS, T.MARGIN, 1.0, "line")
    layout.heading(fig, a[0], top, "a", "Profile across metrics (%)", "n = 60 patients; centre is 70, rings every 10")
    radar.radar(fig, (a[0] + a[1] / 2, middle), radius, names, METHODS, est, est - 1.8, est + 1.8, (70, 100), 10)
    diff = est[0] - est[1]
    ax = layout.panel(fig, b, top, 2 * radius, "b", "Ours − Baseline A", "paired difference, points",
                      axis_w=layout.label_w(fig, names), right_w=20, head=head + 8)
    forest.forest(ax, names, diff, diff - 1.4, diff + 1.4, METHODS[0], (-2, 8), [-2, 0, 2, 4, 6, 8])
    ax.set_xlabel("Difference (points)")
    return save(fig, out, "fig6_radar", Caption(
        claim="Ours gains most on surface distance and precision and matches Baseline A on sensitivity and volume",
        panels={"a": "each metric on one shared radial scale from 70 to 100", "b": "paired difference to the closest baseline, same metric order"},
        n="60 patients", uncertainty="95% patient bootstrap CI, shaded around each outline in a", test="none, descriptive; filled markers in b mark intervals excluding zero",
        notes="The area of a radar polygon has no meaning; read each spoke. " + SYN))
