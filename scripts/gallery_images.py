"""Gallery image panel grid. All content is synthetic."""

from __future__ import annotations

import numpy as np

from figkit import images, layout
from figkit import tokens as T
from figkit.export import Caption, save
from figkit.layout import text_at


def _phantom(rng, shift: float, radius: float):
    """(HU slice, lesion mask) 128 x 128 at 1 mm."""
    y, x = np.mgrid[:128, :128]
    hu = np.full((128, 128), -1000.0)
    hu[((x - 64) / 56) ** 2 + ((y - 66) / 46) ** 2 < 1] = 40
    hu[((x - 46) / 28) ** 2 + ((y - 58) / 22) ** 2 < 1] = 105
    lesion = (x - 44 - shift) ** 2 + (y - 56) ** 2 < radius ** 2
    hu[lesion] = 45
    hu[(x - 66) ** 2 + (y - 94) ** 2 < 81] = 700
    return hu + rng.normal(0, 7, hu.shape), lesion


def fig_images(out: str, rng) -> dict:
    tile, left, top = 33.0, 22.0, 5.0
    cols = ["Baseline", "Follow-up", "Reference", "Ours", "Baseline A"]
    fig = layout.figure("double", top + 2 * tile + T.TILE_SPACE + 5)
    ax = images.tiles(fig, left, top, 2, 5, 31.2)
    for c, name in enumerate(cols):
        text_at(fig, left + c * (31.2 + T.TILE_SPACE), top - 1.4, name, T.PT_HEAD)
    for r, (name, sub, err) in enumerate((("Median case", "DSC 50th pct", 1.0), ("Failure case", "DSC 5th pct", 6.0))):
        y = top + r * (31.2 + T.TILE_SPACE)
        layout.heading(fig, T.MARGIN, y, "ab"[r])
        text_at(fig, T.MARGIN, y + 8, name.replace(" ", "\n"), T.PT_BODY, va="top")
        text_at(fig, T.MARGIN, y + 16, sub, T.PT_NOTE, color=T.INK2, va="top")
        (b0, _), (hu, ref) = _phantom(rng, 0, 9), _phantom(rng, 2, 11)
        pred = np.roll(ref, int(err), axis=1)
        for c, a in enumerate(ax[r]):
            images.show(a, images.window(b0 if c == 0 else hu, "abdomen"), (1, 1))
        images.contour(ax[r, 2], ref, "reference")
        for c, role, shift in ((3, "ours", int(err)), (4, "comparator", int(err) + 5)):
            p = np.roll(ref, shift, axis=1)
            images.contour(ax[r, c], ref, "reference")
            images.contour(ax[r, c], p, role)
            images.tag(ax[r, c], f"DSC {2 * (p & ref).sum() / (p.sum() + ref.sum()):.2f}")
    images.scalebar(ax[0, 0], 1.0, 20)
    return save(fig, out, "fig4_images", Caption(
        claim="Errors of ours are boundary shifts, while the baseline loses the lesion in hard cases",
        panels={"a": "case at the median DSC", "b": "case at the 5th percentile DSC"},
        n="2 patients, chosen by DSC percentile", uncertainty="none, single cases", test="none",
        notes="Axial CT, abdomen window (W 400, L 40). Solid amber, reference; violet, ours; dashed cyan, baseline A. Synthetic phantom."))
