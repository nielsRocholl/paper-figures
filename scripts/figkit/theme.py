"""Font resolution, rcParams and the active venue."""

from __future__ import annotations

import sys
from pathlib import Path

import matplotlib as mpl
from matplotlib import font_manager
from matplotlib import pyplot as plt

from figkit import tokens as T
from figkit.venues import VENUES, Venue

FONT_DIR = Path(__file__).resolve().parents[2] / "assets" / "fonts"
FONT_URL = "https://raw.githubusercontent.com/ArtifexSoftware/urw-base35-fonts/master/fonts"


def resolve_font() -> str:
    for f in sorted(FONT_DIR.glob("*.ttf")):
        font_manager.fontManager.addfont(str(f))
    have = {f.name for f in font_manager.fontManager.ttflist}
    if T.FONT_CANON in have:
        return T.FONT_CANON
    fix = f"for s in Regular Bold Italic BoldItalic; do curl -sSfL -o '{FONT_DIR}'/NimbusSans-$s.ttf {FONT_URL}/NimbusSans-$s.ttf; done"
    for family in T.FONT_FALLBACK:
        if family in have:
            print(f"figkit: {T.FONT_CANON} missing, using {family}. Canonical look needs: {fix}", file=sys.stderr)
            return family
    raise FileNotFoundError(f"none of {(T.FONT_CANON,) + T.FONT_FALLBACK} installed. Fix: {fix}")


def apply(venue: str = "default") -> Venue:
    """Set every rcParam the language relies on and return the venue."""
    assert venue in VENUES, f"venue {venue!r} vs expected one of {sorted(VENUES)}"
    font = resolve_font()
    plt.rcdefaults()
    mpl.rcParams.update({
        "font.family": "sans-serif", "font.sans-serif": [font], "font.size": T.PT_BODY,
        "mathtext.fontset": "custom", "mathtext.rm": font, "mathtext.it": f"{font}:italic", "mathtext.bf": f"{font}:bold",
        "axes.unicode_minus": True, "text.color": T.INK,
        "figure.facecolor": T.BG, "axes.facecolor": T.BG, "savefig.facecolor": T.BG,
        "axes.edgecolor": T.RULE, "axes.linewidth": T.LW_SPINE, "axes.spines.top": False, "axes.spines.right": False,
        "axes.labelcolor": T.INK, "axes.labelsize": T.PT_HEAD, "axes.labelpad": T.LABEL_PAD, "axes.titlesize": T.PT_HEAD,
        "axes.axisbelow": True, "axes.grid": False, "grid.color": T.HAIR, "grid.linewidth": T.LW_GRID,
        "xtick.color": T.RULE, "ytick.color": T.RULE, "xtick.labelcolor": T.INK2, "ytick.labelcolor": T.INK2,
        "xtick.labelsize": T.PT_BODY, "ytick.labelsize": T.PT_BODY,
        "xtick.major.width": T.LW_SPINE, "ytick.major.width": T.LW_SPINE, "xtick.minor.width": 0.4, "ytick.minor.width": 0.4,
        "xtick.major.size": T.TICK_LEN, "ytick.major.size": T.TICK_LEN, "xtick.minor.size": 1.2, "ytick.minor.size": 1.2,
        "xtick.major.pad": T.TICK_PAD, "ytick.major.pad": T.TICK_PAD,
        "lines.solid_capstyle": "round", "lines.dash_capstyle": "round", "lines.solid_joinstyle": "round",
        "legend.frameon": False, "legend.fontsize": T.PT_BODY, "hatch.linewidth": 0.4,
        "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none", "pdf.compression": 9,
        "savefig.dpi": T.PNG_DPI, "savefig.bbox": None, "savefig.pad_inches": 0, "path.simplify": False,
    })
    return VENUES[venue]
