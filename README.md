# PowerShiftBench

**A controllable benchmark for evaluating the robustness of power-inspection vision models under multi-dimensional data distribution shifts.**

[中文说明](README_zh.md) · [Methodology](docs/methodology.md) · [Release checklist](docs/release-checklist.md)

PowerShiftBench creates matched, shifted variants of the same evaluation images, so a model's performance degradation can be attributed to a controlled data shift rather than differences in image difficulty. The included reference workflow uses insulator-defect detection, but the benchmark is detector-agnostic.

## What it does

- Applies seven interpretable shift operators: gamma, HSV, Gaussian blur, motion blur, JPEG compression, noise, and semi-transparent occlusion.
- Defines ten reproducible scenarios, including foggy, night, high-speed, transmission, occlusion, and extreme conditions.
- Computes a **Composite Degradation Index (CDI)** combining shift intensity and shift coverage.
- Converts a model's per-scenario metric into performance degradation **R**, then fits `R = S × CDI + b`; the slope **S** is the model's shift-sensitivity score.
- Produces portable CSV and JSON reports from metrics exported by any detector.

## Quick start

```bash
git clone https://github.com/<your-account>/power-shift-bench.git
cd power-shift-bench
python -m venv .venv
.venv\Scripts\activate  # Windows PowerShell
pip install -e ".[dev]"

# Inspect the standard scenarios and their CDI values
psbench list-scenes

# Generate matched shifted image folders from an evaluation set
psbench generate --input path/to/images --output artifacts/shifted --seed 42

# Analyse model metrics exported to a two-column CSV: scene,metric
psbench analyze --metrics examples/demo_metrics.csv --output reports/demo
```

For example, a YOLO workflow can evaluate every subdirectory under `artifacts/shifted/`, collect each scenario's `mAP50`, and write them to a CSV. The benchmark deliberately does not bundle a detector, model weight, or power-grid dataset.

## Method

| Quantity | Meaning |
| --- | --- |
| CDI | Prior, configuration-only degradation score in `[0, 100]`; combines strength and coverage. |
| `R` | Relative performance degradation: `(P_clean − P_shifted) / P_clean × 100%`. |
| `S` | Slope of the CDI–R least-squares fit; a larger positive value means greater sensitivity to shifts. |

The benchmark applies every scenario to every input image. This paired design keeps the image population fixed across conditions.

## Project layout

```text
src/powershiftbench/   Core package and CLI
examples/              Metric-file example only; no private imagery
docs/                  Method, release and data-governance guidance
tests/                 Unit tests for CDI and reporting
```

## Data, models, and reproducibility

- Do not commit operational inspection imagery, annotations, trained weights, or internal reports.
- Keep dataset paths outside the repository and provide a public toy example or documented download process instead.
- Record the detector version, checkpoint hash, hardware, image size, inference thresholds, random seed, metric, and validation split for every published result.
- Before publishing results, verify that each image folder has the corresponding labels and that the validation log reports non-zero instance counts where annotations exist.

## Status

This is a clean research-tool skeleton extracted from an internal prototype. It is ready for public-code development, but **does not yet claim benchmark results**. Publish numerical comparisons only after the end-to-end label mapping and evaluation configuration are validated.

## License

The public license must be chosen by the repository owner before release. See the [release checklist](docs/release-checklist.md); MIT is a suitable default only after confirming that every included file may be released under it.
