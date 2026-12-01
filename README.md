# Scientific Visualization tool evaluation

Tools: Ripser `0.6.15`, Persim `0.4.1`.

Ripser computes Vietoris–Rips persistence diagrams. Persim plots them and computes bottleneck distance between two diagrams (how far apart their birth–death points are after the best matching, allowing matches to the diagonal).

The main score is longest finite H1 lifetime (0 if none). Dominance gap and bottleneck to the clean diagram are secondary checks.

That score separates circle from disk when noise is mild. It fails when σ is comparable to the radius. Raising n strengthens the circle bar; the disk bar stays short. For detection, a threshold is set from many disk scores (null) to target about 5% false positives; that only works while new disks look like the null disks at the same (n, σ).

Limits: synthetic 2D geometry; isotropic Gaussian noise; fixed radius; one main score; null needs known (n, σ).

## Run

```sh
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/analysis.py         
python src/hole_detection.py    
```

Fixed seeds. No data download.

## Repo

- `src/analysis.py` — noise and density / runtime
- `src/hole_detection.py` — disk-null threshold, FPR, detection
- `src/sampling.py` — circle, disk, shared noise
- `src/persistence.py` — Ripser with H1 summary
- `src/plotting.py` — figures
- `src/utils.py` — save csv / png / environment.json

## Docs

- [Ripser](https://ripser.scikit-tda.org/en/latest/)
- [Persim](https://persim.scikit-tda.org/en/latest/)
