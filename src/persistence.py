"""Ripser diagrams and the H1 numbers we report."""

import numpy as np
from ripser import ripser


def compute_diagrams(points):
    return ripser(points, maxdim=1)["dgms"]


def h1_summary(h1):
    """Longest / second H1 lifetimes; 0 if that bar is missing."""
    finite = h1[np.isfinite(h1).all(axis=1)]
    lifetimes = np.sort(finite[:, 1] - finite[:, 0])[::-1]
    longest = lifetimes[0] if len(lifetimes) else 0.0
    second = lifetimes[1] if len(lifetimes) > 1 else 0.0
    return {
        "num_H1_intervals": len(finite),
        "max_H1_persistence": longest,
        "second_H1_persistence": second,
        "dominance_gap": longest - second,
    }


def rms_radius(points):
    centered = points - points.mean(axis=0)
    return np.sqrt(np.mean(np.sum(centered ** 2, axis=1)))
