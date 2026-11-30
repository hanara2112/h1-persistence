# SV tool evaluation: Ripser and Persim

**Assignment.** Evaluate Ripser and Persim (TDA) on a simple shape task.

- **Tools:** Ripser `0.6.15`, Persim `0.4.1`
- **Question:** Does longest H1 persistence separate a noisy circle from a filled disk?
- **Score:** longest finite H1 lifetime (Vietoris–Rips, Euclidean, coefficients mod 2)

## Start here

1. Read [guide/tda_report.pdf](guide/tda_report.pdf)
2. Run the scripts below
3. Optional detail: [REPORT.md](REPORT.md), [DETECTION_REPORT.md](DETECTION_REPORT.md)

## Run

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/analysis.py          # → results/
python src/hole_detection.py    # → results/hole_detection/
```

Fixed seeds. No data download.

## Repo

- `src/analysis.py` — noise + density / runtime
- `src/hole_detection.py` — disk-null threshold, FPR, detection
- `src/sampling.py` — circle, disk, shared noise
- `src/persistence.py` — Ripser + H1 summary
- `src/plotting.py` — figures
- `src/utils.py` — save csv / png / environment.json

Outputs: `results/summary.csv` and three figures; `results/hole_detection/summary.csv` and `detection_metrics.png`.
