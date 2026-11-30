"""Noise, density, and runtime for circle vs disk H1 persistence.

Run from repo root: python src/analysis.py
"""

from time import perf_counter

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from persim import bottleneck

from persistence import compute_diagrams, h1_summary, rms_radius
from plotting import plot_analysis_results
from sampling import make_samples
from utils import clear_extra_outputs, results_dir, save_csv, save_environment


NOISE_LEVELS = [0.0, 0.1, 0.3, 0.5, 1.0]
N_POINTS = 100
SEEDS = list(range(42, 52))
EXAMPLE_SEED = 42
SAMPLE_SIZES = [30, 100, 300]
BENCHMARK_NOISE = 0.1
RUNTIME_REPEATS = 3
SHAPES = ["circle", "disk"]
RESULTS_DIR = results_dir()
KEEP = {
    "summary.csv",
    "01_clean_shapes.png",
    "02_circle_noise_examples.png",
    "03_noise_summary.png",
}


def run_noise_experiment():
    """All (seed, shape, σ) trials; also keep seed-42 clouds for figures."""
    records = []
    examples = {}
    for seed in SEEDS:
        samples, noise = make_samples(N_POINTS, seed)
        for shape in SHAPES:
            clean = compute_diagrams(samples[shape])
            for sigma in NOISE_LEVELS:
                points = samples[shape] + sigma * noise
                diagrams = clean if sigma == 0 else compute_diagrams(points)
                metrics = h1_summary(diagrams[1])
                radius = rms_radius(points)
                records.append({
                    "shape": shape,
                    "seed": seed,
                    "noise": sigma,
                    **metrics,
                    "rms_radius": radius,
                    "relative_persistence": metrics["max_H1_persistence"] / radius,
                    "bottleneck_to_clean": bottleneck(clean[1], diagrams[1]),
                })
                if seed == EXAMPLE_SEED:
                    examples[shape, sigma] = (points, diagrams)
    return pd.DataFrame(records), examples


def summarize_noise(trials):
    """Mean ± SD by shape and noise."""
    return trials.groupby(["shape", "noise"]).agg(
        max_mean=("max_H1_persistence", "mean"),
        max_sd=("max_H1_persistence", "std"),
        gap_mean=("dominance_gap", "mean"),
        gap_sd=("dominance_gap", "std"),
        bottleneck_mean=("bottleneck_to_clean", "mean"),
        bottleneck_sd=("bottleneck_to_clean", "std"),
    ).reset_index()


def high_noise_rebound(trials):
    """Count seeds where circle H1 rises from σ=0.5 to 1.0 (raw and / radius)."""
    circle = trials[trials["shape"] == "circle"]
    raw = circle.pivot(index="seed", columns="noise", values="max_H1_persistence")
    rel = circle.pivot(index="seed", columns="noise", values="relative_persistence")
    raw_up = int(((raw[1.0] - raw[0.5]) > 0).sum())
    rel_up = int(((rel[1.0] - rel[0.5]) > 0).sum())
    return raw_up, rel_up


def paired_wins(trials):
    """Per noise level: how many seeds have circle H1 > disk H1."""
    paired = trials.pivot(
        index=["noise", "seed"], columns="shape", values="max_H1_persistence",
    )
    wins = (paired["circle"] > paired["disk"]).groupby("noise").sum()
    return wins.astype(int)


def run_density_benchmark():
    """Persistence and Ripser time vs n at σ=0.1."""
    # Warm-up outside the timed loop.
    clean, _ = make_samples(N_POINTS, EXAMPLE_SEED)
    compute_diagrams(clean["circle"])

    rows = []
    for n in SAMPLE_SIZES:
        for seed in SEEDS:
            samples, noise = make_samples(n, seed)
            for shape in SHAPES:
                points = samples[shape] + BENCHMARK_NOISE * noise
                times = []
                for _ in range(RUNTIME_REPEATS):
                    t0 = perf_counter()
                    diagrams = compute_diagrams(points)
                    times.append(1000 * (perf_counter() - t0))
                rows.append({
                    "shape": shape,
                    "n_points": n,
                    "seed": seed,
                    "median_ms": np.median(times),
                    "max_H1_persistence": h1_summary(diagrams[1])[
                        "max_H1_persistence"
                    ],
                })

    trials = pd.DataFrame(rows)
    return trials.groupby(["shape", "n_points"]).agg(
        runtime_mean_ms=("median_ms", "mean"),
        runtime_sd_ms=("median_ms", "std"),
        persistence_mean=("max_H1_persistence", "mean"),
        persistence_sd=("max_H1_persistence", "std"),
    ).reset_index()


def build_summary(noise_summary, wins, density):
    """Flatten noise + density results into results/summary.csv."""
    circle = noise_summary[noise_summary["shape"] == "circle"].set_index("noise")
    disk = noise_summary[noise_summary["shape"] == "disk"].set_index("noise")
    dens_c = density[density["shape"] == "circle"].set_index("n_points")
    dens_d = density[density["shape"] == "disk"].set_index("n_points")

    rows = []
    for sigma in NOISE_LEVELS:
        rows.append({
            "panel": "noise",
            "noise": sigma,
            "n_points": N_POINTS,
            "circle_mean": circle.loc[sigma, "max_mean"],
            "circle_sd": circle.loc[sigma, "max_sd"],
            "disk_mean": disk.loc[sigma, "max_mean"],
            "disk_sd": disk.loc[sigma, "max_sd"],
            "circle_gap_mean": circle.loc[sigma, "gap_mean"],
            "disk_gap_mean": disk.loc[sigma, "gap_mean"],
            "circle_bottleneck_mean": circle.loc[sigma, "bottleneck_mean"],
            "circle_larger": int(wins.loc[sigma]),
            "n_pairs": len(SEEDS),
            "circle_runtime_ms": np.nan,
            "disk_runtime_ms": np.nan,
        })
    for n in SAMPLE_SIZES:
        rows.append({
            "panel": "density",
            "noise": BENCHMARK_NOISE,
            "n_points": n,
            "circle_mean": dens_c.loc[n, "persistence_mean"],
            "circle_sd": dens_c.loc[n, "persistence_sd"],
            "disk_mean": dens_d.loc[n, "persistence_mean"],
            "disk_sd": dens_d.loc[n, "persistence_sd"],
            "circle_gap_mean": np.nan,
            "disk_gap_mean": np.nan,
            "circle_bottleneck_mean": np.nan,
            "circle_larger": np.nan,
            "n_pairs": np.nan,
            "circle_runtime_ms": dens_c.loc[n, "runtime_mean_ms"],
            "disk_runtime_ms": dens_d.loc[n, "runtime_mean_ms"],
        })
    return pd.DataFrame(rows)


def main():
    RESULTS_DIR.mkdir(exist_ok=True)
    plt.rcParams.update({"figure.dpi": 110, "font.size": 10})

    trials, examples = run_noise_experiment()
    noise_summary = summarize_noise(trials)
    wins = paired_wins(trials)
    raw_up, rel_up = high_noise_rebound(trials)
    density = run_density_benchmark()
    summary = build_summary(noise_summary, wins, density)

    plot_analysis_results(
        examples, noise_summary, RESULTS_DIR, NOISE_LEVELS, EXAMPLE_SEED,
    )
    save_csv(summary, RESULTS_DIR / "summary.csv")
    clear_extra_outputs(RESULTS_DIR, KEEP)
    save_environment(RESULTS_DIR, {
        "noise_levels": NOISE_LEVELS,
        "n_points": N_POINTS,
        "seeds": SEEDS,
        "example_seed": EXAMPLE_SEED,
        "sample_sizes": SAMPLE_SIZES,
        "benchmark_noise": BENCHMARK_NOISE,
        "runtime_repeats": RUNTIME_REPEATS,
        "maxdim": 1,
        "metric": "euclidean",
        "coeff": 2,
        "high_noise_raw_rebound": f"{raw_up}/{len(SEEDS)}",
        "high_noise_relative_rebound": f"{rel_up}/{len(SEEDS)}",
    })

    print(summary[summary["panel"] == "noise"].round(3).to_string(index=False))
    print(summary[summary["panel"] == "density"].round(3).to_string(index=False))
    print(f"High-noise increases: raw {raw_up}/{len(SEEDS)}, relative {rel_up}/{len(SEEDS)}")
    print(f"Saved summary.csv and 3 figures to {RESULTS_DIR}")


if __name__ == "__main__":
    main()
