# Circle vs disk with Ripser and Persim

Does the longest H1 persistence tell a noisy circle from a filled disk?

- [REPORT.md](REPORT.md) — main study
- [DETECTION_REPORT.md](DETECTION_REPORT.md) — detector (~5% FPR)

**Code**

- `src/analysis.py` — noise / density / runtime experiment
- `src/hole_detection.py` — threshold detector on held-out clouds
- `src/sampling.py` — circle, disk, shared Gaussian noise
- `src/persistence.py` — Ripser diagrams and H1 metrics
- `src/plotting.py` — figures
- `src/utils.py` — save csv, figures, environment.json

**Outputs**

- `results/summary.csv` — noise + density numbers
- `results/01_clean_shapes.png` — clean circle vs disk
- `results/02_circle_noise_examples.png` — one circle across σ
- `results/03_noise_summary.png` — persistence vs noise
- `results/hole_detection/summary.csv` — FPR, detection, AUC
- `results/hole_detection/detection_metrics.png` — detection curves

**Run** (Python 3.11+)

```sh
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/analysis.py
python src/hole_detection.py
```

Seeds are fixed; no data download needed.
