import numpy as np

from powershiftbench.analysis import analyze
from powershiftbench.core import SCENES, calculate_cdi, enhance_image


def test_cdi_baseline_and_full_scene():
    assert calculate_cdi({})["cdi"] == 0.0
    assert calculate_cdi(SCENES["extreme"]["modules"])["cdi"] > 0


def test_enhancement_preserves_image_shape():
    image = np.full((40, 60, 3), 100, dtype=np.uint8)
    enhanced = enhance_image(image, {"noise_injection": "light"}, seed=42)
    assert enhanced.shape == image.shape
    assert enhanced.dtype == np.uint8


def test_analysis_has_positive_sensitivity_for_degrading_metrics():
    report = analyze({"baseline": .9, "gamma_light": .88, "gamma_medium": .8, "gamma_heavy": .7})
    assert report["linear_fit"]["S"] > 0
    assert len(report["results"]) == 4
