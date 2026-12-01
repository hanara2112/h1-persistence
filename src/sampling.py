"""Sample circle and disk (one paired experiment for a given seed)."""

import numpy as np
import numpy.random as rng

def make_samples(n_points, seed):
    rng.seed(seed)
    angles = rng.uniform(0, 2 * np.pi, n_points)   # random angles
    circle = np.column_stack([np.cos(angles), np.sin(angles)]) # unit circle
    noise = rng.standard_normal(circle.shape) # shared Gaussian noise
    radius = np.sqrt(rng.uniform(0, 1, n_points)) # shrink by sqrt(U)
    disk = radius[:, None] * circle
    return {"circle": circle, "disk": disk}, noise
