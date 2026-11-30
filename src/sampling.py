"""Circle and disk samples with shared Gaussian noise (paired within a seed)."""

import numpy as np


def make_samples(n_points, seed):
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * np.pi, n_points)
    circle = np.column_stack([np.cos(angles), np.sin(angles)])
    noise = rng.standard_normal(circle.shape)
    # sqrt(U) → disk uniform by area
    radius = np.sqrt(rng.uniform(0, 1, n_points))
    disk = radius[:, None] * circle
    return {"circle": circle, "disk": disk}, noise
