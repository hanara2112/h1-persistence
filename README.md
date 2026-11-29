# Circle vs disk with Ripser and Persim

Does the longest H1 persistence tell a noisy circle from a filled disk?

**Read first**

- [REPORT.md](REPORT.md) — main study
- [DETECTION_REPORT.md](DETECTION_REPORT.md) — follow-up detector (~5% false positives)

**Code**

- `src/analysis.py` — main experiment (noise, density, runtime) → `results/`
- `src/hole_detection.py` — detection follow-up → `results/hole_detection/`

**Outputs**

- `results/noise_trials.csv` / `noise_summary.csv` — H1 scores by seed and by noise level
- `results/runtime_*.csv` — Ripser timings
- `results/hole_detection/summary.csv` — thresholds, FPR, detection rate, AUC
- `results/hole_detection/*.png` — detection figures

**Run** (Python 3.11)

```sh
python3.11 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python src/analysis.py
python src/hole_detection.py
```

Seeds are fixed; no data download needed.
