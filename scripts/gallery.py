"""Reference gallery: one rendered example of every plot type, on synthetic data. Copy a block, swap in real data.

    PYTHONPATH=<skill>/scripts python <skill>/scripts/gallery.py [out_dir]
"""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

from gallery_stats import fig_comparison, fig_curves, fig_relations
from gallery_images import fig_images
from gallery_rows import fig_rows
from gallery_zoom import fig_narrow, fig_radar

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parents[1] / "examples" / "gallery")
    for make in (fig_comparison, fig_curves, fig_relations, fig_images, fig_narrow, fig_radar, fig_rows):
        res = make(out, np.random.default_rng(0))
        print(f"{res['png']}  {res['width_mm']} x {res['height_mm']} mm")
