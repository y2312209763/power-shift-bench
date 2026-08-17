"""Command-line interface for PowerShiftBench."""

from __future__ import annotations

import argparse
import shutil
from pathlib import Path

import cv2

from .analysis import analyze, load_metrics, write_report
from .core import IMAGE_EXTENSIONS, SCENES, calculate_cdi, enhance_image, image_seed


def _list_scenes(_: argparse.Namespace) -> int:
    print(f"{'scene':<20} {'CDI (%)':>8}  description")
    print("-" * 72)
    for name, scene in SCENES.items():
        print(f"{name:<20} {calculate_cdi(scene['modules'])['cdi']:>8.2f}  {scene['description']}")
    return 0


def _generate(args: argparse.Namespace) -> int:
    source, destination = Path(args.input), Path(args.output)
    if not source.is_dir():
        raise ValueError(f"Input directory does not exist: {source}")
    selected = list(SCENES) if not args.scenes else [part.strip() for part in args.scenes.split(",")]
    unknown = set(selected) - set(SCENES)
    if unknown:
        raise ValueError(f"Unknown scenario(s): {', '.join(sorted(unknown))}")
    images = [path for path in sorted(source.rglob("*")) if path.is_file() and path.suffix.lower() in IMAGE_EXTENSIONS]
    if not images:
        raise ValueError(f"No supported images found in {source}")
    for scene_name in selected:
        configuration, output_root = SCENES[scene_name]["modules"], destination / scene_name
        for image_path in images:
            relative = image_path.relative_to(source)
            target = output_root / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            if scene_name == "baseline":
                shutil.copy2(image_path, target)
                continue
            image = cv2.imread(str(image_path))
            if image is None:
                raise ValueError(f"Could not read image: {image_path}")
            if not cv2.imwrite(str(target), enhance_image(image, configuration, image_seed(args.seed, scene_name, relative))):
                raise RuntimeError(f"Could not write image: {target}")
        print(f"Generated {scene_name}: {len(images)} images, CDI={calculate_cdi(configuration)['cdi']:.2f}%")
    return 0


def _analyze(args: argparse.Namespace) -> int:
    report = analyze(load_metrics(Path(args.metrics)))
    json_path, csv_path = write_report(report, Path(args.output))
    fit = report["linear_fit"]
    # Use ASCII here so the command works in Windows terminals using a GBK code page.
    print(f"{fit['equation']}  R2={fit['R_squared']:.4f}")
    print(f"Wrote {json_path} and {csv_path}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(prog="psbench", description="Controllable distribution-shift benchmarking for vision models")
    subparsers = parser.add_subparsers(dest="command", required=True)
    list_parser = subparsers.add_parser("list-scenes", help="list standard scenarios and CDI")
    list_parser.set_defaults(handler=_list_scenes)
    generate_parser = subparsers.add_parser("generate", help="create matched shifted image folders")
    generate_parser.add_argument("--input", required=True, help="input image directory")
    generate_parser.add_argument("--output", required=True, help="output root directory")
    generate_parser.add_argument("--seed", type=int, default=42)
    generate_parser.add_argument("--scenes", help="comma-separated scenario names; default: all")
    generate_parser.set_defaults(handler=_generate)
    analyze_parser = subparsers.add_parser("analyze", help="fit CDI-performance degradation from a metrics CSV")
    analyze_parser.add_argument("--metrics", required=True, help="CSV with scene,metric columns")
    analyze_parser.add_argument("--output", required=True, help="report directory")
    analyze_parser.set_defaults(handler=_analyze)
    args = parser.parse_args()
    try:
        return args.handler(args)
    except (OSError, ValueError, RuntimeError) as exc:
        parser.error(str(exc))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
