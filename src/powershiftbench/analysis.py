"""Metric-file parsing and CDI--performance-degradation analysis."""

from __future__ import annotations

import csv
import json
from pathlib import Path

import numpy as np

from .core import SCENES, calculate_cdi


def load_metrics(path: Path) -> dict[str, float]:
    """Load a CSV with required columns: scene,metric."""
    with path.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    if not rows or not {"scene", "metric"}.issubset(rows[0]):
        raise ValueError("Metrics CSV must contain scene,metric columns")
    return {row["scene"].strip(): float(row["metric"]) for row in rows}


def analyze(metrics: dict[str, float]) -> dict:
    """Compute R values, fit CDI--R, and return a serializable report."""
    if "baseline" not in metrics:
        raise ValueError("Metrics must include a baseline row")
    baseline = metrics["baseline"]
    if baseline <= 0:
        raise ValueError("Baseline metric must be positive")
    rows = []
    for scene, definition in SCENES.items():
        if scene not in metrics:
            continue
        cdi = calculate_cdi(definition["modules"])["cdi"]
        shifted = metrics[scene]
        rows.append({"scene": scene, "cdi": cdi, "p_clean": baseline, "p_shifted": shifted, "r": round((baseline - shifted) / baseline * 100, 4)})
    if len(rows) < 2:
        raise ValueError("At least baseline and one shifted scenario are required")
    x, y = np.array([row["cdi"] for row in rows]), np.array([row["r"] for row in rows])
    slope, intercept = np.polyfit(x, y, 1)
    prediction = slope * x + intercept
    total = ((y - y.mean()) ** 2).sum()
    r_squared = 0.0 if total == 0 else float(1 - ((y - prediction) ** 2).sum() / total)
    return {"metric": "user_supplied", "p_clean_baseline": baseline, "linear_fit": {"equation": f"R = {slope:.6f} * CDI + ({intercept:.4f})", "S": round(float(slope), 6), "b": round(float(intercept), 4), "R_squared": round(r_squared, 4)}, "total_scenes": len(rows), "results": rows}


def write_report(report: dict, output_dir: Path) -> tuple[Path, Path]:
    output_dir.mkdir(parents=True, exist_ok=True)
    json_path, csv_path = output_dir / "robustness_report.json", output_dir / "robustness_report.csv"
    json_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    with csv_path.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=["scene", "cdi", "p_clean", "p_shifted", "r"])
        writer.writeheader()
        writer.writerows(report["results"])
    return json_path, csv_path
