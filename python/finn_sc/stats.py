"""Small, dependency-light statistics used by the analysis layer.

Every function here is deterministic and covered by tests/test_stats.py.

References
----------
Mann, H. B. (1945) Econometrica 13, 245-259.          (Mann-Kendall test)
Sen, P. K. (1968) JASA 63, 1379-1389.                  (Sen slope)
Holm, S. (1979) Scand. J. Statist. 6, 65-70.           (Holm step-down adjustment)
Hamed, K. H.; Rao, A. R. (1998) J. Hydrol. 204, 182-196. (positive serial correlation inflates the
                                                       Mann-Kendall rejection rate; lag-1 check)
van de Wiel, M. A.; Di Bucchianico, A. (2001) J. Statist. Plann. Inference 92, 133-145.
                                                       (exact null distribution of Spearman's rho)
"""
from __future__ import annotations

import math
from functools import lru_cache
from typing import Dict, Iterable, Tuple

import numpy as np


def mann_kendall(y: Iterable[float]) -> Dict[str, float]:
    """Mann-Kendall trend test with tie correction, normal approximation and
    continuity correction, plus the Sen slope (median of pairwise slopes).

    Returns n, S, tau (S / (n(n-1)/2)), z, two-sided p, sen (units per step) and
    sen_pct_mean (Sen slope as % of the series mean).
    """
    y = np.asarray(list(y), float)
    n = len(y)
    s = 0.0
    for i in range(n - 1):
        s += np.sign(y[i + 1:] - y[i]).sum()
    _, t = np.unique(y, return_counts=True)
    var = (n * (n - 1) * (2 * n + 5) - sum(k * (k - 1) * (2 * k + 5) for k in t)) / 18.0
    if s > 0:
        z = (s - 1) / math.sqrt(var)
    elif s < 0:
        z = (s + 1) / math.sqrt(var)
    else:
        z = 0.0
    p = 2 * (1 - 0.5 * (1 + math.erf(abs(z) / math.sqrt(2))))
    slopes = [(y[j] - y[i]) / (j - i) for i in range(n - 1) for j in range(i + 1, n)]
    sen = float(np.median(slopes))
    return dict(n=n, S=int(s), tau=s / (n * (n - 1) / 2), z=z, p=p, sen=sen,
                sen_pct_mean=sen / y.mean() * 100)


def lag1_autocorrelation(y: Iterable[float]) -> float:
    """Sample lag-1 autocorrelation r1 = sum_t (y_t - m)(y_{t+1} - m) / sum_t (y_t - m)^2.

    Used to check the independence assumption of the Mann-Kendall test: positive serial correlation
    increases the probability of detecting a trend when none exists (Hamed and Rao, 1998).
    """
    y = np.asarray(list(y), float)
    d = y - y.mean()
    return float((d[:-1] * d[1:]).sum() / (d * d).sum())


def holm(pvalues: Iterable[float]) -> np.ndarray:
    """Holm (1979) step-down adjusted p-values, in the original order."""
    p = np.asarray(list(pvalues), float)
    m = len(p)
    order = np.argsort(p)
    adj = np.minimum(1.0, np.maximum.accumulate(p[order] * (m - np.arange(m))))
    out = np.empty(m)
    out[order] = adj
    return out


@lru_cache(maxsize=None)
def spearman_null_distribution(n: int) -> Tuple[np.ndarray, int]:
    """Exact null distribution of D = sum_i (i - pi(i))^2 over the n! permutations pi of n untied ranks.

    Spearman's rho is 1 - 6 D / (n (n^2 - 1)), so the distribution of D is that of rho when the two series
    have no ties and every pairing of their ranks is equally likely. The permutations are counted by a
    dynamic programme over the sets of ranks already used (2^n states), with integer arithmetic; the counts
    add to n!. Returns (probabilities of D = 0..Dmax, Dmax), with Dmax = n (n^2 - 1) / 3. Meant for n <= 16.
    """
    if not 2 <= n <= 16:
        raise ValueError("the exact distribution is implemented for 2 <= n <= 16")
    dmax = n * (n * n - 1) // 3
    states = {0: [1] + [0] * dmax}
    for i in range(n):
        new: dict = {}
        for mask, vec in states.items():
            top = max(k for k, v in enumerate(vec) if v)
            for j in range(n):
                if mask >> j & 1:
                    continue
                d = (i - j) ** 2
                tgt = new.get(mask | (1 << j))
                if tgt is None:
                    tgt = [0] * (dmax + 1)
                    new[mask | (1 << j)] = tgt
                for k in range(top + 1):
                    if vec[k]:
                        tgt[k + d] += vec[k]
        states = new
    counts = states[(1 << n) - 1]
    if sum(counts) != math.factorial(n):
        raise AssertionError("the permutation counts do not add to n!")
    return np.array([c / math.factorial(n) for c in counts], float), dmax


def spearman_exact_p(rho: float, n: int) -> float:
    """Two-sided exact p-value of a Spearman coefficient of n pairs without ties.

    p = P(|rho*| >= |rho|) under the permutation distribution of spearman_null_distribution. The
    coefficient must correspond to an integer D (it does when neither series has ties); otherwise a
    ValueError is raised, because the distribution with ties is another one.
    """
    pmf, dmax = spearman_null_distribution(int(n))
    d = (1.0 - float(rho)) * n * (n * n - 1) / 6.0
    dr = int(round(d))
    if abs(d - dr) > 1e-6 or not 0 <= dr <= dmax:
        raise ValueError("rho does not correspond to untied ranks (D = %.6f)" % d)
    lo, hi = min(dr, dmax - dr), max(dr, dmax - dr)
    if lo == hi:
        return 1.0
    return float(min(1.0, pmf[:lo + 1].sum() + pmf[hi:].sum()))


def gini(x: Iterable[float]) -> float:
    """Gini index of non-negative values (0 = equal, -> 1 = concentrated).

    G = (n + 1 - 2 * sum_i C_i / C_n) / n with C the cumulative sum of the
    values sorted in ascending order (Lorenz-curve form)."""
    v = np.sort(np.asarray(list(x), float))
    if (v < 0).any():
        raise ValueError("Gini index requires non-negative values")
    n = len(v)
    c = np.cumsum(v)
    return float((n + 1 - 2 * np.sum(c) / c[-1]) / n)


def cv_percent(x: Iterable[float]) -> float:
    """Coefficient of variation (%) with the sample standard deviation (ddof = 1)."""
    v = np.asarray(list(x), float)
    return float(np.std(v, ddof=1) / np.mean(v) * 100)
