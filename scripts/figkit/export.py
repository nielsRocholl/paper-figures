"""Save = audit, then PDF + SVG + PNG + caption (colour proof sheet only on request). A figure without its caption facts does not save."""

from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from matplotlib.figure import Figure
from matplotlib.ticker import FuncFormatter
from matplotlib.transforms import Bbox

from figkit import tokens as T
from figkit.audit import check_pdf_fonts, check_texts, drawn_texts
from figkit.color import simulate
from figkit.zoom import check_hidden


@dataclass
class Caption:
    claim: str  # one sentence: the message, with the number that proves it
    panels: dict  # letter -> what is shown
    n: str  # counts of independent units (patients) and of observations
    uncertainty: str  # what bars, bands and boxes are, and how computed
    test: str  # statistical test, pairing, correction; or "none, descriptive"
    notes: str = ""  # window, scale, case selection, abbreviations


def _localise(fig: Figure) -> None:
    mark = fig.venue.decimal
    if mark == ".":
        return
    swap = lambda s: re.sub(r"(?<=\d)\.(?=\d)", mark, s)  # noqa: E731
    for ax in fig.axes:
        for a in (ax.xaxis, ax.yaxis):
            old = a.get_major_formatter()
            a.set_major_formatter(FuncFormatter(lambda v, p, f=old: swap(f(v, p))))
    for t in drawn_texts(fig):
        t.set_text(swap(t.get_text()))


def _crop(fig: Figure, name: str) -> Bbox:
    """Column width kept, ink centred; height trimmed or padded to ink + MARGIN."""
    b = fig.get_tightbbox(fig.canvas.get_renderer())
    W = fig.get_figwidth()
    side = (W - b.width) / 2 / T.MM
    assert T.MARGIN_MIN <= side <= T.MARGIN_MAX, f"{name}: side margin {side:.2f} mm vs {T.MARGIN_MIN} to {T.MARGIN_MAX} mm (ink {b.width / T.MM:.1f} of {W / T.MM:.0f} mm); fit panels with layout.columns, give the last one right_w"
    h = b.height / T.MM + 2 * T.MARGIN
    assert h <= fig.venue.max_height, f"{name}: height {h:.0f} mm vs max {fig.venue.max_height:.0f} mm; split the figure"
    return Bbox([[b.x0 - side * T.MM, b.y0 - T.MARGIN * T.MM], [b.x1 + side * T.MM, b.y1 + T.MARGIN * T.MM]])


def _proof(png: Path, out: Path) -> None:
    img = plt.imread(png)[..., :3]
    img = img[::2, ::2]
    gap = np.zeros((12, img.shape[1], 3)) + 0.5
    plt.imsave(out, np.concatenate([img, gap, simulate(img, "grey"), gap, simulate(img, "deutan")]))


def _caption_md(c: Caption, notes: list) -> str:
    panels = " ".join(f"**{k}**, {v.rstrip('.')}." for k, v in c.panels.items())
    parts = [f"**{c.claim.rstrip('.')}.**", panels, f"n: {c.n.rstrip('.')}.", f"Uncertainty: {c.uncertainty.rstrip('.')}.", f"Test: {c.test.rstrip('.')}.", c.notes]
    parts += notes
    return " ".join(p for p in parts if p) + "\n"


def save(fig: Figure, out_dir: str, name: str, caption: Caption, proof: bool = False) -> dict:
    for field in ("claim", "n", "uncertainty", "test"):
        assert getattr(caption, field).strip(), f"caption.{field} is empty; reviewers will ask, state it"
    assert sorted(caption.panels) == sorted(fig.letters), f"caption panels {sorted(caption.panels)} vs letters drawn {sorted(fig.letters)}"
    _localise(fig)
    bad = check_hidden(fig)
    assert not bad, f"{name}: " + "; ".join(bad)
    bad = check_texts(fig)
    assert not bad, f"{name}: {len(bad)} text problems:\n  " + "\n  ".join(bad[:20])
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    crop = _crop(fig, name)
    paths = {k: out / f"{name}.{k}" for k in ("pdf", "svg", "png")}
    for fmt, p in paths.items():
        fig.savefig(p, dpi=T.PNG_DPI, bbox_inches=crop)
    bad = check_pdf_fonts(paths["pdf"])
    assert not bad, "; ".join(bad)
    paths["caption"] = out / f"{name}_caption.md"
    if proof:  # PNG, greyscale and deuteranopia stacked
        paths["proof"] = out / f"{name}_proof.png"
        _proof(paths["png"], paths["proof"])
    paths["caption"].write_text(_caption_md(caption, getattr(fig, "fk_notes", [])))
    plt.close(fig)
    return {k: str(v) for k, v in paths.items()} | {"width_mm": round(crop.width / T.MM, 1), "height_mm": round(crop.height / T.MM, 1)}
