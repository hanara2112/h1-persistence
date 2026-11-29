# Circle vs Disk with Persistent Homology

## Abstract

Does the longest H1 persistence separate a sampled circle from a filled disk? We compute Vietoris–Rips persistence with Ripser, take the longest loop lifetime as the score, and compare paired clouds under Gaussian noise and different sample sizes. The score separates the shapes with no noise and under mild noise, and becomes steadier with more points. At noise as large as the radius the gap collapses; a later rise in persistence is shared by both shapes and mostly tracks cloud spread, not recovery of the original hole.

## Background

A circle has a hole; a filled disk does not. Persistent homology records loop lifetimes in a point cloud across distance scales [1, 2]. Connect two points when they are at most distance `r` apart, and fill a triangle when all three edges exist (Vietoris–Rips). As `r` grows, a loop born at `b` and filled at `d` has persistence `d − b`. The H1 diagram is the set of points `(b, d)`.

For a dense unit circle the longest bar should approach `√3 ≈ 1.73` [3]; for a disk it should stay short. Ripser computes the diagrams [4]; Persim plots them and compares them with bottleneck distance [5]. The score used below is the longest finite H1 persistence.

## Method

We drew `n` uniform angles. Circle points lie on the unit circle; disk points reuse those angles with radii `√U` (`U` uniform on `[0,1]`) so the disk is uniform by area. One standard Gaussian noise array per seed gives noisy clouds as clean points plus `σ` times that array, so comparisons within a seed are paired.

Ripser used Euclidean distance, H0/H1, coefficients mod 2, and no cutoff or subsampling [4]. From each H1 diagram we recorded the longest persistence, the second-longest, and their difference (dominance gap), plus bottleneck distance to that trial’s clean diagram [5]. For the rise at high noise we also divided longest persistence by RMS radius.

Noise runs: `n = 100`, `σ = 0, 0.1, 0.3, 0.5, 1.0`, seeds 42–51, both shapes. Density runs: `σ = 0.1`, `n = 30, 100, 300`, same seeds; Ripser timed three times per cloud (median kept). Values below are mean ± sample SD across seeds.

## Results

### Clean shapes

Without noise the circle’s longest H1 persistence is 1.421 ± 0.045 and the disk’s is 0.212 ± 0.040. The circle is larger in all 10 pairs. The circle’s dominance gap equals its longest bar (1.421); the disk’s is only 0.054. So the clean circle shows one dominant loop, while the disk shows only short features. The circle value sits below `√3 ≈ 1.73`, as expected for a finite sample of 100 points [3].

![Clean circle and disk with persistence diagrams](results/01_clean_shapes.png)

### Noise

As Gaussian noise increases, the circle’s longest H1 falls sharply and the gap to the disk closes:

| Noise σ | Circle longest | Disk longest |
|---|---|---|
| 0.0 | 1.421 ± 0.045 | 0.212 ± 0.040 |
| 0.1 | 1.119 ± 0.069 | 0.195 ± 0.038 |
| 0.3 | 0.461 ± 0.068 | 0.185 ± 0.029 |
| 0.5 | 0.285 ± 0.068 | 0.190 ± 0.053 |
| 1.0 | 0.375 ± 0.076 | 0.352 ± 0.053 |

![Circle clouds and diagrams across noise levels, seed 42](results/02_circle_noise_examples.png)

![Longest persistence and dominance gap](results/03_noise_summary.png)

Through σ = 0.3 the circle remains larger in every paired seed; at σ = 0.5 in 9/10; at σ = 1.0 in only 6/10. At that highest noise the means (0.375 vs 0.352) and dominance gaps (0.082 vs 0.075) are nearly the same, so longest persistence no longer separates the shapes.

From σ = 0.5 to 1.0 both shapes’ scores rise. For the circle the rise is +0.090 in all 10 seeds, but after dividing by RMS radius it remains in only 3/10. The rebound is therefore better read as a more spread-out cloud than as return of the original hole.

Bottleneck distance from each noisy circle diagram to its clean diagram [5] reaches about 0.711 at σ = 0.3–0.5 and 0.667 at σ = 1.0. That plateau is near half the clean persistence (1.42/2 ≈ 0.71), the cost of matching a feature to the diagonal, which is consistent with loss of the clean long bar rather than recovery of the same loop.

![Bottleneck distance to each trial's clean reference](results/04_bottleneck.png)

### Density and runtime

At σ = 0.1, raising `n` from 30 to 300 increases mean circle persistence from 0.824 to 1.222 and reduces SD from 0.204 to 0.056. Disk means stay between 0.162 and 0.195. Denser sampling strengthens and stabilises the circle signal without producing a comparable disk signal.

Computation time grows with `n` (about 40 ms for a 300-point circle here):

| Points | Circle time (ms) | Disk time (ms) |
|---|---|---|
| 30 | 0.177 ± 0.008 | 0.160 ± 0.006 |
| 100 | 1.826 ± 0.283 | 1.019 ± 0.050 |
| 300 | 40.053 ± 6.708 | 10.845 ± 0.666 |

![Runtime and persistence by sample size](results/05_density_runtime.png)

## Conclusion

The numbers above support the abstract summary. This report only uses paired comparisons, so it does not say whether the same score can flag new circles while keeping false alarms on disks under control. That is taken up in [DETECTION_REPORT.md](DETECTION_REPORT.md).

## References

1. R. Ghrist. Barcodes: the persistent topology of data. *Bull. AMS* 45(1):61–75, 2008.
2. H. Edelsbrunner, D. Letscher and A. Zomorodian. Topological persistence and simplification. *Discrete Comput. Geom.* 28:511–533, 2002.
3. M. Adamaszek and H. Adams. The Vietoris–Rips complexes of a circle. *Pacific J. Math.* 290(1):1–40, 2017.
4. C. Tralie, N. Saul and R. Bar-On. Ripser.py: a lean persistent homology library for Python. *JOSS* 3(29):925, 2018. [paper](https://joss.theoj.org/papers/10.21105/joss.00925) · [API](https://ripser.scikit-tda.org/en/latest/reference/stubs/ripser.ripser.html)
5. [Persim documentation](https://persim.scikit-tda.org/en/latest/) (plotting and bottleneck distance)
