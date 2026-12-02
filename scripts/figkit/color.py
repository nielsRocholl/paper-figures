"""OKLab colour maps, text-on-fill contrast and colour-vision-deficiency simulation (Machado et al. 2009)."""

from __future__ import annotations

import itertools

import numpy as np
from matplotlib.colors import ListedColormap, to_rgb

from figkit.tokens import DIV_ANCHORS, INK, SEQ_ANCHORS

_LMS = np.array([[0.4122214708, 0.5363325363, 0.0514459929], [0.2119034982, 0.6806995451, 0.1073969566], [0.0883024619, 0.2817188376, 0.6299787005]])
_LAB = np.array([[0.2104542553, 0.7936177850, -0.0040720468], [1.9779984951, -2.4285922050, 0.4505937099], [0.0259040371, 0.7827717662, -0.8086757660]])
CVD = {
    "protan": np.array([[0.152286, 1.052583, -0.204868], [0.114503, 0.786281, 0.099216], [-0.003882, -0.048116, 1.051998]]),
    "deutan": np.array([[0.367322, 0.860646, -0.227968], [0.280085, 0.672501, 0.047413], [-0.011820, 0.042940, 0.968881]]),
    "tritan": np.array([[1.255528, -0.076749, -0.178779], [-0.078411, 0.930809, 0.147602], [0.004733, 0.691367, 0.303900]]),
}


def linearise(rgb: np.ndarray) -> np.ndarray:
    return np.where(rgb <= 0.04045, rgb / 12.92, ((rgb + 0.055) / 1.055) ** 2.4)


def encode(lin: np.ndarray) -> np.ndarray:
    lin = np.clip(lin, 0, 1)
    return np.where(lin <= 0.0031308, 12.92 * lin, 1.055 * lin ** (1 / 2.4) - 0.055)


def oklab(lin: np.ndarray) -> np.ndarray:
    return np.cbrt(np.clip(lin, 0, None) @ _LMS.T) @ _LAB.T


def _path(anchors: tuple, n: int) -> np.ndarray:
    """OKLab polyline through `anchors`, resampled at equal perceived steps."""
    lab = oklab(np.stack([linearise(np.array(to_rgb(a))) for a in anchors]))
    t = np.linspace(0, len(anchors) - 1, 4096)
    i = np.minimum(t.astype(int), len(anchors) - 2)
    dense = lab[i] + (t - i)[:, None] * (lab[i + 1] - lab[i])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(dense, axis=0), axis=1))])
    return np.stack([np.interp(np.linspace(0, s[-1], n), s, dense[:, k]) for k in range(3)], axis=1)


def _cmap(lab: np.ndarray, name: str) -> ListedColormap:
    return ListedColormap(encode((lab @ np.linalg.inv(_LAB).T) ** 3 @ np.linalg.inv(_LMS).T), name=name)


SEQUENTIAL = _cmap(_path(SEQ_ANCHORS, 256), "fig_seq")
DIVERGING = _cmap(np.concatenate([_path(DIV_ANCHORS[:3], 128), _path(DIV_ANCHORS[2:], 128)]), "fig_div")


def luminance(color: str) -> float:
    return float(np.array([0.2126, 0.7152, 0.0722]) @ linearise(np.array(to_rgb(color))))


def contrast(a: str, b: str) -> float:
    """WCAG contrast ratio."""
    lo, hi = sorted((luminance(a), luminance(b)))
    return (hi + 0.05) / (lo + 0.05)


def ink_on(fill: str) -> str:
    return "#FFFFFF" if contrast("#FFFFFF", fill) > contrast(INK, fill) else INK


def separation(colors: dict) -> list:
    """Per colour pair: OKLab distance x100 for normal and deficient vision. >= 8 good; 6-8 needs a second cue."""
    rows = []
    for (na, a), (nb, b) in itertools.combinations(colors.items(), 2):
        la, lb = linearise(np.array(to_rgb(a))), linearise(np.array(to_rgb(b)))
        row = {"pair": f"{na}/{nb}", "normal": 100 * np.linalg.norm(oklab(la) - oklab(lb))}
        for kind, m in CVD.items():
            row[kind] = 100 * np.linalg.norm(oklab(m @ la) - oklab(m @ lb))
        rows.append(row)
    return rows


def simulate(img: np.ndarray, kind: str) -> np.ndarray:
    """(H, W, 3) sRGB image as seen with `kind`: 'grey', 'protan', 'deutan' or 'tritan'."""
    lin = linearise(img[..., :3])
    if kind == "grey":
        return np.repeat(encode(lin @ np.array([0.2126, 0.7152, 0.0722]))[..., None], 3, axis=2)
    return encode(lin @ CVD[kind].T)
