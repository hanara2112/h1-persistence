"""Sample a circle and a filled disk, with the same noise draw for pairing."""

import numpy as np


def make_samples(n_points, seed):
    """Circle, filled disk (same angles), and one shared noise array."""
    rng = np.random.default_rng(seed)
    angles = rng.uniform(0, 2 * np.pi, n_points)
    circle = np.column_stack([np.cos(angles), np.sin(angles)])
    noise = rng.standard_normal(circle.shape)
    # sqrt(U) -> uniform by area
    radius = np.sqrt(rng.uniform(0, 1, n_points))
    disk = radius[:, None] * circle
    return {"circle": circle, "disk": disk}, noise
