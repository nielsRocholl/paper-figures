"""Every number and colour of the design language. Change a look here, never in a figure script.

Units: mm for layout on paper, pt for type and strokes. Figures are authored at print size and included at scale 1.0.
"""

from __future__ import annotations

from dataclasses import dataclass

MM = 1 / 25.4  # inches per mm
PT_MM = 25.4 / 72  # mm per pt

# Neutrals: warm greys, never pure or cool black
BG = "#FFFFFF"
INK = "#1C1A17"  # headings, axis labels, category names
INK2 = "#5C5851"  # tick labels, whiskers, secondary text
INK3 = "#918C84"  # reference lines, comparator 1
RULE = "#D6D3CC"  # spines, ticks
HAIR = "#EBE9E4"  # gridlines
FAINT = "#F3F2EE"  # lightest data tint
TRACK = "#E4E1DA"  # empty bar track, histograms

ACCENT = "#4F46C5"  # the subject of the claim ("ours")
ACCENT_MID = "#A5A1E6"  # variant / ablation of the subject


@dataclass(frozen=True)
class Series:
    """One method or group: the same name wears the same colour, marker and dash in every figure of a paper."""

    name: str
    color: str
    marker: str = "o"
    strong: bool = False  # bold labels: the subject only
    line: str | None = None  # stroke colour when the fill is too light for lines
    dash: tuple | None = None  # None = solid


def ours(name: str) -> Series:
    return Series(name, ACCENT, "o", strong=True)


def ours_variant(name: str) -> Series:
    return Series(name, ACCENT_MID, "o", line="#8681D6", dash=(0, (3, 1.6)))


def comparator(name: str, i: int = 0) -> Series:
    """Grey comparators, at most 3; each differs in lightness, marker and dash."""
    looks = [(INK3, "s", None, None), ("#C2BDB3", "D", "#A39D92", (0, (2.4, 1.6))), (INK2, "^", None, (0, (0.8, 1.4)))]
    assert 0 <= i < len(looks), f"comparator {i} vs expected 0..{len(looks) - 1}; merge or move extra methods to a table"
    color, marker, line, dash = looks[i]
    return Series(name, color, marker, line=line, dash=dash)


def category(name: str, i: int) -> Series:
    """Unordered classes with no subject (cohorts, lesion types), at most 5. Always keep marker + text label with hue."""
    looks = [("#5B95E0", "o", None, None), ("#B8432F", "s", (0, (3, 1.6)), None), ("#A5D99B", "D", (0, (0.8, 1.4)), "#7CBF72"),
             ("#7B4FA8", "^", (0, (5, 1.4, 0.8, 1.4)), None), ("#C99A2E", "v", (0, (1.8, 1.2)), None)]
    assert 0 <= i < len(looks), f"category {i} vs expected 0..{len(looks) - 1}; use small multiples instead"
    color, marker, dash, line = looks[i]
    return Series(name, color, marker, line=line, dash=dash)


SEQ_ANCHORS = (FAINT, "#D9D5CD", "#918C84", "#2E2B27")  # magnitude: warm grey, never the accent
DIV_ANCHORS = ("#241E6E", ACCENT, FAINT, "#C27C2C", "#5E3A12")  # signed values around a true zero

# Overlays on greyscale images: (colour, dash)
OVERLAY = {"reference": ("#F2B134", None), "ours": ("#A59DFF", None), "comparator": ("#58D3D3", (0, (3, 1.5))),
           "comparator2": ("#FFFFFF", (0, (1, 1.2)))}

# Type scale (pt at print size). Only these four sizes exist; the audit rejects any other.
PT_LETTER = 8.0  # bold panel letter
PT_HEAD = 7.0  # panel heading, axis label
PT_BODY = 6.5  # tick, category, legend, direct and value labels
PT_NOTE = 6.0  # n =, intervals, colour-bar ticks, scale bars
PT_SCALE = (PT_NOTE, PT_BODY, PT_HEAD, PT_LETTER)
FONT_CANON = "Nimbus Sans"  # free Helvetica; identical on every machine when bundled in assets/fonts
FONT_FALLBACK = ("Arial", "Liberation Sans")  # same advance widths: layout survives, letter shapes differ slightly

# Strokes and marks (pt)
LW_SPINE = 0.5
LW_GRID = 0.4
LW_REF = 0.6  # zero, identity, chance
LW_DATA = 1.1
WHISKER = INK  # error bars are the darkest mark on a bar: never the colour of fill or dots
LW_WHISKER = 1.0
WHISKER_EDGE = 1.4  # white rim added to the whisker width (half on each side)
CAP_PT = 4.2  # full whisker cap width
LW_BOX = 0.7  # box and box whiskers
LW_FOREST = 0.9  # forest interval line
LW_CENSOR = 0.7
CENSOR_PT = 3.4
HALO_PT = 1.6
MARKER_PT = 3.2
DOT_PT = 1.4  # per-unit dots
DOT_ALPHA = 0.55
DOT_ALPHA_BAR = 0.45  # fainter behind error bars
BAND_ALPHA = 0.15
TICK_LEN = 2.0
TICK_PAD = 1.6
LABEL_PAD = 2.5
DODGE_PT = 3.2

# Layout (mm). These are the rhythm that makes two figures look like siblings.
MARGIN = 2.0  # ink to page edge (exact top and bottom; sides may be MARGIN_MIN..MARGIN_MAX)
MARGIN_MIN, MARGIN_MAX = 1.4, 4.0
COL_GUTTER = 4.0  # between panel cells in a row
ROW_GUTTER = 5.0  # between panel rows
LETTER_GAP = 1.4  # panel letter to heading
LINE = 3.0  # baseline step for stacked text lines
HEAD_GAP = 2.4  # last head line to plot area
AXIS_W = 8.0  # y ticks + rotated y label, left of the plot area
FOOT_TICKS = 4.0  # below plot area: x ticks
FOOT_LABEL = 7.5  # below plot area: x ticks + x label
BAR_W = 5.2  # vertical bar width: a "99.9" value label fits above it
DOT_CLEAR = 1.25  # half-width of the dot-free strip down the middle of a bar, reserved for the whisker
BAR_SPACE = 1.4  # between bars of a group
GROUP_SPACE = 2.4  # minimum between groups
HBAR_H = 2.2  # horizontal bar height
HBAR_PITCH = 4.6  # row pitch of horizontal bars (bar plus interval rail)
RAIL_DROP = 0.9  # interval rail below its horizontal bar
TEXT_CLEAR = 0.6  # minimum horizontal space between two texts
ROW_PITCH = 4.0  # forest row pitch
BOX_W = 3.0
BOX_SPACE = 0.8  # between box+dots units of a group
CELL_MM = 11.0  # matrix cell: a ten-letter column name fits
CELL_SPACE = 0.5
TILE_SPACE = 0.8  # between image tiles
LABEL_SPACE = 1.0  # mark to its text
SWATCH = 1.8
SWATCH_LINE = 4.0
LEGEND_SPACE = 3.2  # between legend entries

PNG_DPI = 600
