# Detecting a Circle from Longest Persistence

## Abstract

Can longest H1 persistence detect a circle while keeping false positives on disks near 5%? Building on [REPORT.md](REPORT.md), we calibrate a threshold on disk scores and test it on held-out circles and disks across noise levels and sample sizes. Detection is strong at low noise, and at σ = 0.3 when sampling is dense enough; it fails at σ ≥ 0.5. The high-noise rebound raises disk scores too, so the threshold rises and detection gets worse.

## Method

Same shapes, noise model, and Ripser settings as the main report [2]. Score = longest finite H1 persistence (0 if none).

For each `(n, σ)` with `n ∈ {30, 100, 300}` and `σ ∈ {0, 0.1, 0.3, 0.5, 1.0}`: 199 disks set the threshold, 200 new disks give FPR, and 200 new circles give detection rate. All 8,985 clouds use distinct seeds from 424242; calibration and test sets do not overlap.

Threshold = 190th smallest of the 199 calibration scores (`k = ceil((199 + 1)(1 − 0.05)) = 190`). Flag only if score > threshold. This targets about 5% FPR for new disks under exchangeability with the calibration set [1]. ROC-AUC uses the raw scores with no threshold.

## Results

| Points | Noise | Detection | FPR | ROC-AUC |
|---|---|---|---|---|
| 30 | 0.0 | 99.5% | 6.0% | 0.999 |
| 30 | 0.1 | 97.5% | 5.5% | 0.992 |
| 30 | 0.3 | 61.5% | 4.5% | 0.857 |
| 30 | 0.5 | 22.5% | 5.0% | 0.736 |
| 30 | 1.0 | 17.0% | 9.0% | 0.565 |
| 100 | 0.0 | 100.0% | 3.5% | 1.000 |
| 100 | 0.1 | 100.0% | 5.5% | 1.000 |
| 100 | 0.3 | 97.5% | 4.5% | 0.989 |
| 100 | 0.5 | 35.5% | 5.5% | 0.823 |
| 100 | 1.0 | 4.5% | 4.0% | 0.609 |
| 300 | 0.0 | 100.0% | 7.0% | 1.000 |
| 300 | 0.1 | 100.0% | 6.5% | 1.000 |
| 300 | 0.3 | 99.0% | 7.5% | 0.999 |
| 300 | 0.5 | 21.5% | 6.0% | 0.826 |
| 300 | 1.0 | 8.5% | 4.0% | 0.611 |

![False-positive rate, detection rate, and ROC-AUC](results/hole_detection/detection_metrics.png)

![Test scores and independently calibrated thresholds](results/hole_detection/scores_and_thresholds.png)

At σ = 0 and 0.1, detection is near 100% for all three `n`, with FPR near 5%. At σ = 0.3, density matters: 100 points give 97.5% detection (95% CI 94.3–99.2%) and 4.5% FPR (2.1–8.4%); 30 points give only 61.5%. At σ = 0.5 and 1.0, detection is weak even at 300 points.

At σ = 0.5, AUC is still about 0.82–0.83 for `n = 100` and 300, but thresholded detection is only 21.5–35.5%: circles often rank higher, yet not high enough to clear the disk-based cut.

In this study’s `n = 100` runs, mean circle persistence rises from 0.298 at σ = 0.5 to 0.366 at σ = 1.0, while the disk rises from 0.217 to 0.335. The threshold moves from 0.313 to 0.509 and detection falls from 35.5% to 4.5%, so the rebound does not help detection.

## Conclusion

The abstract summary holds under the limits of this design: the threshold assumes a known radius, noise level, `n`, and disk null, and observed FPR ranged from 3.5% to 9.0% across conditions, so the 5% target is approximate for a single calibration.

## References

1. A. Angelopoulos and S. Bates. A gentle introduction to conformal prediction and distribution-free uncertainty quantification. [arXiv:2107.07511](https://arxiv.org/abs/2107.07511), 2021. (threshold rank rule)
2. [Ripser API](https://ripser.scikit-tda.org/en/latest/reference/stubs/ripser.ripser.html)
