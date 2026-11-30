"""Calibrate longest-H1 threshold on disks; test on held-out disks and circles.

Run from repo root: python src/hole_detection.py
"""

from math import ceil
from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy.stats import binomtest
from sklearn.metrics import roc_auc_score

from persistence import compute_diagrams, h1_summary
from plotting import plot_detection_metrics
from sampling import make_samples
from utils import clear_extra_outputs, results_dir, save_csv, save_environment

SAMPLE_SIZES = [30, 100, 300]
NOISE_LEVELS = [0.0, 0.1, 0.3, 0.5, 1.0]
N_CALIBRATION = 199
N_TEST = 200
ALPHA = 0.05
BASE_SEED = 424242
OUTPUT_DIR = results_dir() / "hole_detection"
KEEP = {"summary.csv", "detection_metrics.png"}


def score_clouds(shape, n_points, noise, start_seed, count):
    """Longest H1 for count clouds, seeds start_seed, start_seed+1, ..."""
    rows = []
    for seed in range(start_seed, start_seed + count):
        samples, noise_draw = make_samples(n_points, seed)
        points = samples[shape] + noise * noise_draw
        score = h1_summary(compute_diagrams(points)[1])["max_H1_persistence"]
        rows.append({
            "shape": shape,
            "n_points": n_points,
            "noise": noise,
            "seed": seed,
            "score": score,
        })
    return pd.DataFrame(rows)


def null_threshold(scores, alpha=ALPHA):
    # k = ceil((m+1)(1-α)); detect only if score > k-th smallest null score.
    rank = ceil((len(scores) + 1) * (1 - alpha))
    if rank > len(scores):
        raise ValueError("Need more calibration scores for this alpha.")
    return float(np.sort(scores)[rank - 1])


def rate_with_ci(successes, total):
    ci = binomtest(successes, total).proportion_ci(method="exact")
    return successes / total, ci.low, ci.high


def evaluate(disks, circles, threshold):
    """FPR, detection rate (with CIs), and ROC-AUC."""
    fp = int((disks["score"] > threshold).sum())
    tp = int((circles["score"] > threshold).sum())
    fpr, fpr_lo, fpr_hi = rate_with_ci(fp, len(disks))
    tpr, tpr_lo, tpr_hi = rate_with_ci(tp, len(circles))
    labels = pd.concat([disks, circles], ignore_index=True)
    return {
        "n_points": int(disks["n_points"].iloc[0]),
        "noise": float(disks["noise"].iloc[0]),
        "threshold": threshold,
        "detection_rate": tpr,
        "detection_ci_low": tpr_lo,
        "detection_ci_high": tpr_hi,
        "false_positive_rate": fpr,
        "fpr_ci_low": fpr_lo,
        "fpr_ci_high": fpr_hi,
        "roc_auc": roc_auc_score(labels["shape"] == "circle", labels["score"]),
        "circle_mean": circles["score"].mean(),
        "disk_mean": disks["score"].mean(),
    }


def main():
    t0 = perf_counter()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    plt.rcParams.update({"figure.dpi": 110, "font.size": 10})

    rows = []
    seed = BASE_SEED
    for n_points in SAMPLE_SIZES:
        for noise in NOISE_LEVELS:
            # Null calibration (disks only), then held-out disks and circles.
            null = score_clouds("disk", n_points, noise, seed, N_CALIBRATION)
            seed += N_CALIBRATION
            threshold = null_threshold(null["score"].to_numpy())

            disks = score_clouds("disk", n_points, noise, seed, N_TEST)
            seed += N_TEST
            circles = score_clouds("circle", n_points, noise, seed, N_TEST)
            seed += N_TEST

            row = evaluate(disks, circles, threshold)
            rows.append(row)
            print(
                f"n={n_points:3d}, noise={noise:.1f}: "
                f"FPR={row['false_positive_rate']:.3f}, "
                f"detection={row['detection_rate']:.3f}, "
                f"AUC={row['roc_auc']:.3f}",
                flush=True,
            )

    summary = pd.DataFrame(rows)
    plot_detection_metrics(
        summary, OUTPUT_DIR, SAMPLE_SIZES, NOISE_LEVELS, ALPHA,
    )
    save_csv(summary, OUTPUT_DIR / "summary.csv")
    clear_extra_outputs(OUTPUT_DIR, KEEP)
    save_environment(
        OUTPUT_DIR,
        {
            "sample_sizes": SAMPLE_SIZES,
            "noise_levels": NOISE_LEVELS,
            "n_calibration": N_CALIBRATION,
            "n_test_per_shape": N_TEST,
            "alpha": ALPHA,
            "first_seed": BASE_SEED,
            "last_seed": seed - 1,
            "seed_assignment": (
                "Unique consecutive seeds: size, noise, "
                "calibration disk, test disk, test circle"
            ),
            "score": "Longest finite H1 persistence, zero if empty",
            "rule": "score > sorted_null[ceil((m+1)*(1-alpha))-1]",
            "maxdim": 1,
            "metric": "euclidean",
            "coeff": 2,
            "distance_cutoff": None,
        },
        extra={"elapsed_seconds": perf_counter() - t0},
    )

    print(summary.round(3).to_string(index=False))
    print(f"Saved summary.csv and detection_metrics.png to {OUTPUT_DIR}")
    print(f"Elapsed: {perf_counter() - t0:.1f} seconds")


if __name__ == "__main__":
    main()
