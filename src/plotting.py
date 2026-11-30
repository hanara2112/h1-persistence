"""Figures for the noise study and the detection follow-up."""

import matplotlib.pyplot as plt
import numpy as np
from persim import plot_diagrams

from utils import save_figure

SHAPES = ["circle", "disk"]
COLORS = {"circle": "tab:blue", "disk": "tab:orange"}


def _errorbars(ax, summary, x, mean, sd):
    for shape in SHAPES:
        part = summary[summary["shape"] == shape]
        ax.errorbar(
            part[x], part[mean], yerr=part[sd],
            marker="o", capsize=3, color=COLORS[shape], label=shape,
        )
    ax.grid(alpha=0.25)
    ax.legend()


def plot_clean_shapes(examples, output_dir):
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), layout="constrained")
    for col, shape in enumerate(SHAPES):
        points, diagrams = examples[shape, 0.0]
        ax = axes[0, col]
        ax.scatter(*points.T, s=16, color=COLORS[shape])
        ax.set(xlim=(-1.2, 1.2), ylim=(-1.2, 1.2),
               title=f"Clean {shape}", xlabel="x", ylabel="y")
        ax.set_aspect("equal")
        plot_diagrams(
            diagrams, ax=axes[1, col], show=False,
            xy_range=[-0.1, 2.1, -0.1, 2.1],
            title=f"{shape.capitalize()}: H0 and H1",
        )
    save_figure(fig, output_dir / "01_clean_shapes.png")


def plot_noise_examples(examples, output_dir, noise_levels, example_seed):
    shown = [examples["circle", s] for s in noise_levels]
    xy_lim = 1.1 * max(np.abs(pts).max() for pts, _ in shown)
    dgm_lim = 1.1 * max(
        d[np.isfinite(d)].max()
        for _, dgms in shown for d in dgms if d.size
    )
    fig, axes = plt.subplots(2, len(noise_levels), figsize=(16, 6), layout="constrained")
    for col, sigma in enumerate(noise_levels):
        points, diagrams = examples["circle", sigma]
        ax = axes[0, col]
        ax.scatter(*points.T, s=12)
        ax.set(xlim=(-xy_lim, xy_lim), ylim=(-xy_lim, xy_lim),
               title=f"Noise = {sigma}", xlabel="x", ylabel="y")
        ax.set_aspect("equal")
        plot_diagrams(
            diagrams, ax=axes[1, col], show=False,
            xy_range=[-0.1, dgm_lim, -0.1, dgm_lim],
        )
    fig.suptitle(f"One circle trial (seed {example_seed}); shared axes within each row")
    save_figure(fig, output_dir / "02_circle_noise_examples.png")


def plot_noise_summary(summary, output_dir):
    fig, axes = plt.subplots(1, 2, figsize=(11, 4), layout="constrained")
    titles = ["Longest H1 interval", "Dominance gap: longest − second"]
    for ax, key, title in zip(axes, ["max", "gap"], titles):
        _errorbars(ax, summary, "noise", f"{key}_mean", f"{key}_sd")
        ax.set(xlabel="Noise standard deviation",
               ylabel="Persistence (distance units)", title=title)
    save_figure(fig, output_dir / "03_noise_summary.png")


def plot_analysis_results(examples, noise_summary, output_dir, noise_levels, example_seed):
    plot_clean_shapes(examples, output_dir)
    plot_noise_examples(examples, output_dir, noise_levels, example_seed)
    plot_noise_summary(noise_summary, output_dir)


def plot_detection_metrics(summary, output_dir, sample_sizes, noise_levels, alpha):
    fig, axes = plt.subplots(1, 3, figsize=(13, 4), layout="constrained")
    for n in sample_sizes:
        part = summary[summary["n_points"] == n]
        for ax, metric, prefix in zip(
            axes[:2],
            ["false_positive_rate", "detection_rate"],
            ["fpr", "detection"],
        ):
            err = [
                part[metric] - part[f"{prefix}_ci_low"],
                part[f"{prefix}_ci_high"] - part[metric],
            ]
            ax.errorbar(
                part["noise"], part[metric], yerr=err,
                marker="o", capsize=3, label=f"n = {n}",
            )
        axes[2].plot(part["noise"], part["roc_auc"], marker="o", label=f"n = {n}")

    axes[0].axhline(alpha, color="black", linestyle=":", label="Nominal 5%")
    axes[2].axhline(0.5, color="black", linestyle=":", label="Chance ranking")
    for ax, title in zip(axes, ["False-positive rate", "Detection rate", "ROC-AUC"]):
        ax.set(xlabel="Gaussian noise SD", ylabel=title,
               ylim=(-0.03, 1.03), xticks=noise_levels)
        ax.grid(alpha=0.25)
        ax.legend(fontsize=8)
    axes[0].set(ylim=(0, 0.16), yticks=[0, 0.05, 0.10, 0.15])
    fig.suptitle("Independent test clouds; rate bars are pointwise 95% exact intervals")
    save_figure(fig, output_dir / "detection_metrics.png")
