"""Gallery figures with data: comparison, curves, relations. All numbers are synthetic."""

from __future__ import annotations

import numpy as np

from figkit import axis, bars, dist, forest, layout, lines, matrix, stats
from figkit import tokens as T
from figkit.export import Caption, save
from figkit.text import end_labels, note

METHODS = [T.ours("Ours"), T.comparator("Baseline A", 0), T.comparator("Baseline B", 1)]
SYN = "Synthetic data, layout reference only."


def fig_comparison(out: str, rng) -> dict:
    units = np.arange(60)
    base = rng.beta(7, 3, 60) * 100
    dsc = [np.clip(base + shift + rng.normal(0, 4, 60), 0, 100) for shift in (5, 0, -4)]
    top, h = 5.0, 34.0
    fig = layout.figure("double", top + layout.head_mm(True) + h + layout.foot_mm() + 8)
    a, b, c = layout.columns(fig, [1.0, 1.15, 1.35])
    axis.legend(fig, METHODS, T.MARGIN, 1.0)
    head = layout.head_mm(True, values=True)
    ax = layout.panel(fig, a, top, h, "a", "Mean DSC (%)", "n = 60 patients", head=head)
    est = np.array([[stats.bootstrap(d, units, B=2000)] for d in dsc])
    bars.bars(ax, ["Test set"], METHODS, est[..., 0], est[..., 1], est[..., 2], (0, 100), points=[[d] for d in dsc])
    axis.scale(ax, "y", (0, 100), 20)
    ax = layout.panel(fig, b, top, h, "b", "DSC per patient (%)", "by lesion size", head=head)
    small = rng.permutation(60) < 30
    dist.box_strip(ax, ["< 10 mm", "≥ 10 mm"], [[d[small], d[~small]] for d in dsc], METHODS, (0, 100))
    axis.scale(ax, "y", (0, 100), 20)
    names = ["Liver", "Lung", "Kidney", "Adrenal", "Lymph node", "Bone"]
    d = np.array([stats.paired_delta(np.clip(base + rng.normal(m, 6, 60), 0, 100), base, units, B=2000) for m in (7, 5.5, 4, 2.5, 0.8, -0.5)])
    ax = layout.panel(fig, c, top, len(names) * T.ROW_PITCH, "c", "Ours − Baseline A", "paired difference, DSC points",
                      axis_w=layout.label_w(fig, names), right_w=19, head=head)
    forest.forest(ax, names, d[:, 0], d[:, 1], d[:, 2], METHODS[0], (-5, 12), [-5, 0, 5, 10])
    ax.set_xlabel("Difference (points)")
    return save(fig, out, "fig1_comparison", Caption(
        claim="Ours improves lesion DSC over both baselines on the synthetic test set",
        panels={"a": "mean DSC with per-patient dots", "b": "per-patient DSC by lesion size", "c": "paired difference per organ"},
        n="60 patients, one lesion each", uncertainty="95% percentile bootstrap CI over patients (2000 resamples); boxes show median, IQR and 1.5 IQR",
        test="none, descriptive; filled markers in c mark intervals excluding zero", notes=SYN))


def fig_curves(out: str, rng) -> dict:
    top, h = 5.0, 36.0
    fig = layout.figure("double", top + layout.head_mm(True) + h + T.FOOT_LABEL + 3 * T.LINE)
    a, b, c = layout.columns(fig, 3)
    axis.legend(fig, METHODS, T.MARGIN, 1.0, "line")
    ax = layout.panel(fig, a, top, h, "a", "Robustness to click error", "DSC (%), n = 60 patients", right_w=13)
    x = np.arange(4)
    ys = [np.array(v, float) for v in ([76, 74, 72, 69], [75, 68, 55, 39], [66, 49, 30, 17])]
    for k, (y, s) in enumerate(zip(ys, METHODS)):
        lines.points(ax, x, y, y - 4, y + 4, s, k, 3)
    axis.scale(ax, "y", (0, 100), 20)
    ax.set_xlim(-0.35, 3.35)
    ax.set_xticks(x, ["0", "2", "4", "8"])
    ax.set_xlabel("Click offset (mm)")
    end_labels(ax, 3.1, [y[-1] for y in ys], METHODS)
    ax = layout.panel(fig, b, top, h, "b", "Detection ROC", "500 scans, 120 with lesion", axis_w=10)
    fpr = np.linspace(0, 1, 200)
    for s, k in zip(METHODS[:2], (0.14, 0.3)):
        tpr = fpr ** k
        lines.curve(ax, fpr, tpr, np.clip(tpr - 0.05 * np.sin(np.pi * fpr) ** 0.5, 0, 1), np.clip(tpr + 0.04 * np.sin(np.pi * fpr) ** 0.5, 0, 1), s)
        lines.operating_point(ax, 0.1, 0.1 ** k, s)
    lines.reference(ax, "identity")
    for name in ("x", "y"):
        axis.scale(ax, name, (0, 1), 0.2, "{:.1f}")
    ax.set_box_aspect(1)
    ax.set_anchor("NW")
    for row, (s, auc) in enumerate(zip(METHODS[:2], ("0.88 (0.85 to 0.91)", "0.76 (0.72 to 0.80)"))):
        note(ax, 0.98, 0.16 - 0.08 * row, f"AUC {auc}", ha="right", color=T.ACCENT if s.strong else T.INK2)
    ax.set_xlabel("1 − specificity")
    ax.set_ylabel("Sensitivity")
    ax = layout.panel(fig, c, top, h, "c", "Progression-free survival", "by predicted risk group", axis_w=10, right_w=2)
    groups = [T.category("Low risk", 0), T.category("High risk", 1)]
    times, rows = [0, 6, 12, 18, 24], []
    for s, scale in zip(groups, (34, 15)):
        t, e = rng.exponential(scale, 90), rng.uniform(0, 40, 90)
        obs, event = np.minimum(np.minimum(t, e), 24), (t <= e) & (t <= 24)
        tt, sv, lo, hi, ct, cs = stats.kaplan_meier(obs, event)
        lines.curve(ax, tt, sv, lo, hi, s, step=True)
        lines.censor_ticks(ax, ct, cs, s)
        rows.append([int((obs >= u).sum()) for u in times])
    axis.scale(ax, "x", (0, 24), 6)
    axis.scale(ax, "y", (0, 1), 0.2, "{:.1f}")
    ax.set_xlabel("Months")
    ax.set_ylabel("Probability")
    lines.at_risk(ax, times, rows, groups)
    axis.legend(fig, groups, c[0] + 12, top + layout.head_mm(True) + h - 7, "line", stack=True)
    return save(fig, out, "fig2_curves", Caption(
        claim="Ours stays accurate as clicks drift, and detects at higher sensitivity",
        panels={"a": "DSC against click offset", "b": "ROC with operating points at 90% specificity", "c": "Kaplan-Meier curves"},
        n="a, 60 patients; b, 500 scans; c, 90 patients per group", uncertainty="a, 95% CI; b, 95% bootstrap band; c, 95% log-log Greenwood band; ticks mark censoring",
        test="none, descriptive", notes=SYN))


def fig_relations(out: str, rng) -> dict:
    top = 1.0
    mw, mh = matrix.size_mm(3, 3)
    fig = layout.figure("double", 66)
    a, b, c = layout.columns(fig, [1.25, 1.0, 1.3])
    layout.heading(fig, a[0], top, "a", "Lesion status (% of row)", "reference ↓, predicted →")
    names = ["persistent", "new", "gone"]
    axw = layout.label_w(fig, names)
    ax = layout.axes_mm(fig, a[0] + axw, top + layout.head_mm(True) + 4, mw, mh)
    counts = np.array([420, 96, 74])
    matrix.matrix(ax, np.array([[95, 3, 2], [14, 80, 6], [11, 2, 87.0]]), names, names, 100, counts=counts)
    ax = layout.panel(fig, b, top, 36, "b", "Volume agreement", "n = 200 lesions, log scale", axis_w=10, head=layout.head_mm(True) + 4)
    ref = 10 ** rng.uniform(-1, 2.5, 200)
    matrix.agreement(ax, ref, ref * 10 ** rng.normal(0, 0.12, 200), T.ours("Ours"), (0.05, 600), log=True)
    for setter in (ax.set_xticks, ax.set_yticks):
        setter([0.1, 1, 10, 100], ["0.1", "1", "10", "100"])
    ax.minorticks_off()
    ax.set_xlabel("Reference (mL)")
    ax.set_ylabel("Predicted (mL)")
    rows = ["Not segmented", "Wrong link", "Merge missed", "Split missed"]
    est = np.array([48.0, 31.0, 14.0, 7.0])
    ax = layout.panel(fig, c, top, len(rows) * T.HBAR_PITCH, "c", "Where errors come from", "share of 214 errors (%)",
                      axis_w=layout.label_w(fig, rows), right_w=16, head=layout.head_mm(True) + 4)
    bars.hbars(ax, rows, [T.ACCENT] + [T.INK3] * 3, est, est - 6, est + 6, (0, 60), "{:.0f}")
    axis.scale(ax, "x", (0, 60), 20, grid=False)
    return save(fig, out, "fig3_relations", Caption(
        claim="Missed segmentation, not matching, causes about half of all tracking errors",
        panels={"a": "confusion matrix, row-normalised", "b": "predicted against reference volume with identity line", "c": "error sources, largest first"},
        n="590 lesions (a), 200 lesions (b), 214 errors (c), 60 patients", uncertainty="c, 95% patient bootstrap CI", test="none, descriptive", notes=SYN))
