"""Shift operators, standard scenarios, and CDI calculation."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Callable, Mapping

import cv2
import numpy as np

DIMENSION_WEIGHTS = {"D1": 0.30, "D2": 0.25, "D3": 0.20, "D4": 0.25}
BETA = {"light": 1.2, "medium": 1.5, "heavy": 2.0}
MODULE_DIMENSION = {
    "gamma": "D1", "hsv_shift": "D1", "gaussian_blur": "D2",
    "motion_blur": "D2", "jpeg_compression": "D3", "noise_injection": "D3",
    "occlusion": "D4",
}
IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff", ".webp"}

SCENES = {
    "baseline": {"description": "Unmodified images", "modules": {}},
    "gamma_light": {"description": "Light gamma shift", "modules": {"gamma": "light"}},
    "gamma_medium": {"description": "Medium gamma shift", "modules": {"gamma": "medium"}},
    "gamma_heavy": {"description": "Heavy gamma shift", "modules": {"gamma": "heavy"}},
    "foggy": {"description": "Optical and blur/noise composite", "modules": {"gamma": "medium", "hsv_shift": "light", "gaussian_blur": "heavy", "noise_injection": "light"}},
    "night": {"description": "Dark/bright gamma, noise, light blur", "modules": {"gamma": "heavy", "noise_injection": "medium", "gaussian_blur": "light"}},
    "highspeed": {"description": "Motion blur composite", "modules": {"motion_blur": "heavy", "gamma": "light", "noise_injection": "light"}},
    "transmission": {"description": "Compression and signal shift", "modules": {"jpeg_compression": "heavy", "noise_injection": "medium", "hsv_shift": "light"}},
    "occlusion_scene": {"description": "Semi-transparent occlusion composite", "modules": {"occlusion": "heavy", "gaussian_blur": "medium", "gamma": "light"}},
    "extreme": {"description": "All dimensions, mixed severity", "modules": {"gamma": "medium", "gaussian_blur": "medium", "motion_blur": "medium", "jpeg_compression": "light", "hsv_shift": "light", "noise_injection": "light", "occlusion": "light"}},
}


def calculate_cdi(config: Mapping[str, str]) -> dict:
    """Return CDI and intermediate weights for a validated shift configuration."""
    if not config:
        return {"cdi": 0.0, "e_beta": 0.0, "strength": 0.0, "coverage": 0.0, "weights": {}}
    invalid_modules = set(config) - set(MODULE_DIMENSION)
    invalid_levels = {level for level in config.values() if level not in BETA}
    if invalid_modules or invalid_levels:
        raise ValueError(f"Unknown modules {sorted(invalid_modules)} or levels {sorted(invalid_levels)}")
    dimensions = {MODULE_DIMENSION[module] for module in config}
    total_dimension_weight = sum(DIMENSION_WEIGHTS[dimension] for dimension in dimensions)
    raw = {module: DIMENSION_WEIGHTS[MODULE_DIMENSION[module]] / total_dimension_weight * BETA[level] for module, level in config.items()}
    raw_total = sum(raw.values())
    weights = {module: weight / raw_total for module, weight in raw.items()}
    e_beta = sum(weights[module] * BETA[level] for module, level in config.items())
    strength = (e_beta - 1.0) * 100.0
    coverage = len(config) / len(MODULE_DIMENSION) * 100.0
    return {"cdi": round(0.5 * strength + 0.5 * coverage, 2), "e_beta": round(e_beta, 4), "strength": round(strength, 2), "coverage": round(coverage, 2), "weights": {module: round(weight, 4) for module, weight in weights.items()}}


def _gamma(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    ranges = {"light": (0.8, 1.2), "medium": (0.5, 0.8), "heavy": (0.3, 0.5)}
    low, high = ranges[level]
    if level != "light" and rng.random() > 0.5:
        low, high = 1 / high, 1 / low
    return (np.power(image.astype(np.float32) / 255.0, rng.uniform(low, high)) * 255).astype(np.uint8)


def _hsv_shift(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    h, s, v = {"light": (10, .10, .10), "medium": (20, .20, .20), "heavy": (40, .40, .30)}[level]
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[:, :, 0] = (hsv[:, :, 0] + rng.uniform(-h, h)) % 180
    hsv[:, :, 1] = np.clip(hsv[:, :, 1] / 255 + rng.uniform(-s, s), 0, 1) * 255
    hsv[:, :, 2] = np.clip(hsv[:, :, 2] / 255 + rng.uniform(-v, v), 0, 1) * 255
    return cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR)


def _gaussian_blur(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    sigma = rng.uniform(*{"light": (.5, 1), "medium": (1, 2), "heavy": (2, 4)}[level])
    size = int(2 * np.ceil(2 * sigma) + 1)
    return cv2.GaussianBlur(image, (size, size), sigma)


def _motion_blur(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    low, high = {"light": (10, 25), "medium": (25, 60), "heavy": (60, 120)}[level]
    length = int(rng.integers(low, high + 1))
    kernel = np.zeros((length, length), dtype=np.float32)
    kernel[length // 2, :] = 1 / length
    matrix = cv2.getRotationMatrix2D((length / 2, length / 2), rng.uniform(0, 360), 1)
    return cv2.filter2D(image, -1, cv2.warpAffine(kernel, matrix, (length, length)))


def _jpeg_compression(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    quality = int(rng.integers(*{"light": (70, 91), "medium": (40, 71), "heavy": (10, 41)}[level]))
    ok, encoded = cv2.imencode(".jpg", image, [int(cv2.IMWRITE_JPEG_QUALITY), quality])
    if not ok:
        raise RuntimeError("OpenCV could not JPEG-encode image")
    return cv2.imdecode(encoded, cv2.IMREAD_COLOR)


def _noise(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    sigma = {"light": 5, "medium": 15, "heavy": 30}[level]
    return np.clip(image.astype(np.float32) + rng.normal(0, sigma, image.shape), 0, 255).astype(np.uint8)


def _occlusion(image: np.ndarray, level: str, rng: np.random.Generator) -> np.ndarray:
    ratio = rng.uniform(*{"light": (.02, .05), "medium": (.05, .10), "heavy": (.10, .18)}[level])
    patches = {"light": 1, "medium": 2, "heavy": 3}[level]
    height, width = image.shape[:2]
    result = image.copy()
    for _ in range(patches):
        area = height * width * ratio / patches
        aspect = rng.uniform(.5, 2.0)
        patch_h = min(max(1, int(np.sqrt(area / aspect))), height)
        patch_w = min(max(1, int(area / patch_h)), width)
        x, y = int(rng.integers(0, max(1, width - patch_w + 1))), int(rng.integers(0, max(1, height - patch_h + 1)))
        texture = rng.integers(0, 256, (patch_h, patch_w, 3), dtype=np.uint8)
        alpha = rng.uniform(.6, .8) if level == "heavy" else rng.uniform(.4, .7)
        roi = result[y:y + patch_h, x:x + patch_w]
        result[y:y + patch_h, x:x + patch_w] = cv2.addWeighted(texture, alpha, roi, 1 - alpha, 0)
    return result


OPERATORS: dict[str, Callable[[np.ndarray, str, np.random.Generator], np.ndarray]] = {"gamma": _gamma, "hsv_shift": _hsv_shift, "gaussian_blur": _gaussian_blur, "motion_blur": _motion_blur, "jpeg_compression": _jpeg_compression, "noise_injection": _noise, "occlusion": _occlusion}


def enhance_image(image: np.ndarray, config: Mapping[str, str], seed: int = 42) -> np.ndarray:
    """Apply a deterministic configuration to a BGR uint8 image."""
    result = image.copy()
    rng = np.random.default_rng(seed)
    for module in sorted(config):
        result = OPERATORS[module](result, config[module], rng)
    return result


def image_seed(base_seed: int, scenario: str, relative_path: Path) -> int:
    """Create a stable per-image seed independent of traversal order."""
    payload = f"{base_seed}:{scenario}:{relative_path.as_posix()}".encode()
    return int.from_bytes(hashlib.blake2b(payload, digest_size=8).digest(), "big")
