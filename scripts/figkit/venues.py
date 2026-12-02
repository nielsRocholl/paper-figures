"""Journal presets. A venue changes page width, panel-letter case and decimal mark; nothing else, so figures stay siblings."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Venue:
    widths: dict  # column class -> mm
    max_height: float  # mm, leaving room for the caption
    letter_upper: bool = False
    decimal: str = "."


VENUES = {
    "default": Venue({"single": 89.0, "onehalf": 136.0, "double": 183.0}, 170.0),  # Nature widths, fit Medical Image Analysis
    "media": Venue({"single": 90.0, "onehalf": 140.0, "double": 190.0}, 200.0),  # Elsevier artwork sizing
    "lancet": Venue({"single": 75.0, "double": 154.0}, 200.0, letter_upper=True, decimal="·"),
}
