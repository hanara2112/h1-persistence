"""Small helpers for writing results."""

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


def save_figure(figure, path):
    figure.savefig(path, dpi=160)
    plt.close(figure)


def save_csv(table, path, decimals=4):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    table.round(decimals).to_csv(path, index=False)


def clear_extra_outputs(output_dir, keep):
    keep = set(keep) | {"environment.json"}
    for path in Path(output_dir).iterdir():
        if path.is_file() and path.name not in keep and path.suffix in {".csv", ".png"}:
            path.unlink()


def save_environment(output_dir, settings, extra=None):
    info = {
        "python": platform.python_version(),
        "platform": platform.platform(),
        "machine": platform.machine(),
        "packages": {name: version(name) for name in PACKAGES},
        "settings": settings,
    }
    if extra:
        info.update(extra)
    Path(output_dir, "environment.json").write_text(
        json.dumps(info, indent=2) + "\n"
    )
