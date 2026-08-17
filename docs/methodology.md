# Methodology

## Controlled shifts

The benchmark uses four shift dimensions: optical (`gamma`, `hsv_shift`), spatial (`gaussian_blur`, `motion_blur`), signal (`jpeg_compression`, `noise_injection`), and geometric (`occlusion`). Each enabled operator has one of three levels: light, medium, or heavy, with coefficients `1.2`, `1.5`, and `2.0`.

To make the generated condition reproducible, each image receives a deterministic seed derived from the base seed, scenario name, and relative image path. The visual transformation is therefore stable across runs while not forcing every image to receive identical random parameters.

## Composite Degradation Index

Dimension weights are optical `0.30`, spatial `0.25`, signal `0.20`, and geometric `0.25`. Disabled dimensions are removed and the remaining dimension weights are renormalized. For every enabled module `i`:

```text
w_i = alpha'_dimension(i) × beta_i
w'_i = w_i / sum(w_j)
E[beta] = sum(w'_i × beta_i)
strength = (E[beta] − 1.0) / (2.0 − 1.0) × 100
coverage = enabled_modules / 7 × 100
CDI = 0.5 × strength + 0.5 × coverage
```

CDI is a configuration descriptor, not an image-quality score and not a claim of physical severity. Its weights and mapping should be reported and, where possible, calibrated with domain experts or field data.

## Robustness analysis

For a chosen metric (for example mAP50), let `P_clean` be the baseline score and `P_shifted,j` be the score under scenario `j`:

```text
R_j = (P_clean − P_shifted,j) / P_clean × 100%
R = S × CDI + b
```

`S` is the slope estimated by least squares. It should be reported with the metric, scenario set, random seed policy, test-set size, and fit quality `R²`. It is inappropriate to interpret a low `S` as proof of robustness if the fit is poor, the baseline metric is close to zero, or scenarios were not evaluated on paired images.
