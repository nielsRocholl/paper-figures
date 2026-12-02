"""What a reviewer or production editor would bounce, checked before a figure is written."""

from __future__ import annotations

import re
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.text import Text

from figkit import tokens as T


def drawn_texts(fig: Figure) -> list:
    """Every non-empty text that will actually be painted."""
    tick_objs = {id(lab) for ax in fig.axes for a in (ax.xaxis, ax.yaxis) for t in a.get_major_ticks() + a.get_minor_ticks() for lab in (t.label1, t.label2)}
    out = [t for t in fig.findobj(Text) if id(t) not in tick_objs and t.get_visible() and t.get_text().strip()]
    for ax in fig.axes:
        if ax.axison:
            out += [lab for a in (ax.xaxis, ax.yaxis) for t in a._update_ticks() for lab in (t.label1, t.label2) if lab.get_visible() and lab.get_text().strip()]
    return list({id(t): t for t in out}.values())


def check_texts(fig: Figure) -> list:
    """Problems: sizes off the type scale, colliding texts, texts off the page."""
    fig.canvas.draw()
    r = fig.canvas.get_renderer()
    boxes, bad = [], []
    for t in drawn_texts(fig):
        if not any(abs(t.get_fontsize() - s) < 1e-6 for s in T.PT_SCALE):
            bad.append(f"{t.get_text()!r}: {t.get_fontsize()} pt vs scale {T.PT_SCALE}")
        if hasattr(t, "update_positions"):
            t.update_positions(r)
        b = Text.get_window_extent(t, r)
        px = -T.TEXT_CLEAR / 2 * T.MM * fig.dpi  # side by side texts need clear space
        py = 0.35 * fig.dpi / 72  # touching line boxes are fine
        boxes.append((t.get_text(), b.x0 + px, b.y0 + py, b.x1 - px, b.y1 - py))
    for i, (a, ax0, ay0, ax1, ay1) in enumerate(boxes):
        if ax0 < -2 * T.TEXT_CLEAR * T.MM * fig.dpi or ay0 < 0 or ax1 > fig.bbox.width * 1.005 or ay1 > fig.bbox.height:
            bad.append(f"{a!r} runs off the page")
        for b, bx0, by0, bx1, by1 in boxes[i + 1:]:
            if min(ax1, bx1) > max(ax0, bx0) and min(ay1, by1) > max(ay0, by0):
                bad.append(f"{a!r} collides with {b!r}")
    return bad


def check_pdf_fonts(path: Path) -> list:
    raw = Path(path).read_bytes()
    return [f"{path.name} embeds a Type 3 font (not editable)"] if re.search(rb"/Subtype\s*/Type3", raw) else []
