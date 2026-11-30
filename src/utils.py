"""Save figures, tables, and a small environment.json."""

import json
import platform
from importlib.metadata import version
from pathlib import Path

import matplotlib.pyplot as plt

PACKAGES = [
    "numpy", "pandas", "matplotlib", "scipy", "scikit-learn", "ripser", "persim",
]


def results_dir():
    return Path(__file__).resolve().parents[1] / "results"


def save_figure(fig, path):
    fig.savefig(path, dpi=160)
    plt.close(fig)


def save_csv(df, path, decimals=4):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.round(decimals).to_csv(path, index=False)


def save_environment(output_dir, settings, extra=None):
    info = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "packages": {name: version(name) for name in PACKAGES},
        "settings": settings,
    }
    if extra:
        info.update(extra)
    Path(output_dir, "environment.json").write_text(
        json.dumps(info, indent=2) + "\n"
    )
