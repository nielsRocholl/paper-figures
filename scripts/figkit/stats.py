"""The intervals figures must carry. Resample the independent unit (patient), never the lesion or slice."""

from __future__ import annotations

import numpy as np


def _draws(units, B: int, seed: int):
    """Yield row indices of each cluster bootstrap replicate."""
    _, inv = np.unique(units, return_inverse=True)
    rows = [np.flatnonzero(inv == k) for k in range(inv.max() + 1)]
    rng = np.random.default_rng(seed)
    for _ in range(B):
        yield np.concatenate([rows[k] for k in rng.integers(len(rows), size=len(rows))])


def bootstrap(values, units, stat=np.mean, B: int = 10000, seed: int = 0) -> tuple:
    """(estimate, lo, hi): percentile 95% CI over resampled units."""
    v = np.asarray(values)
    assert len(v) == len(units), f"values {len(v)} vs units {len(units)}"
    d = np.array([stat(v[i]) for i in _draws(units, B, seed)])
    return float(stat(v)), *np.percentile(d, [2.5, 97.5]).tolist()


def paired_delta(a, b, units, stat=np.mean, B: int = 10000, seed: int = 0) -> tuple:
    """(delta, lo, hi) of stat(a) - stat(b) with the same resamples for both arms."""
    a, b = np.asarray(a), np.asarray(b)
    assert a.shape == b.shape and len(a) == len(units), f"a {a.shape}, b {b.shape}, units {len(units)} must be paired"
    d = np.array([stat(a[i]) - stat(b[i]) for i in _draws(units, B, seed)])
    return float(stat(a) - stat(b)), *np.percentile(d, [2.5, 97.5]).tolist()


def wilson(k: int, n: int) -> tuple:
    """(proportion, lo, hi) Wilson 95% interval, for independent trials only."""
    assert 0 <= k <= n and n > 0, f"k={k}, n={n}"
    z, p = 1.959964, k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return p, max(0.0, c - h), min(1.0, c + h)


def p_text(p: float) -> str:
    """Exact P to two significant figures, floor at 0.001."""
    return "P < 0.001" if p < 0.001 else f"P = {p:.2g}"


def kaplan_meier(time, event) -> tuple:
    """(t, survival, lo, hi, censor_t, censor_s): step arrays with log-log Greenwood 95% CI."""
    time, event = np.asarray(time, float), np.asarray(event, bool)
    t, s, var = [0.0], [1.0], [0.0]
    for u in np.unique(time[event]):
        n, d = (time >= u).sum(), ((time == u) & event).sum()
        t.append(u)
        s.append(s[-1] * (1 - d / n))
        var.append(var[-1] + (d / (n * (n - d)) if n > d else 0.0))
    t.append(time.max())
    s.append(s[-1])
    var.append(var[-1])
    t, s, var = np.array(t), np.array(s), np.array(var)
    inner = (s > 0) & (s < 1)
    se = np.where(inner, np.sqrt(var) / np.abs(np.log(np.where(inner, s, 0.5))), 0.0)
    lo = np.where(inner, s ** np.exp(1.96 * se), s)
    hi = np.where(inner, s ** np.exp(-1.96 * se), s)
    ct = time[~event]
    return t, s, lo, hi, ct, s[np.searchsorted(t, ct, side="right") - 1]
