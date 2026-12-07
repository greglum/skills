#!/usr/bin/env python3
"""Batch aspect-ratio crops from a text-free master, with metadata stripped.

Dry-run and crop math use stdlib PNG, JPEG, and WebP headers. A live run stages
renders in a private directory, verifies dimensions, then publishes crops and
manifest.json without overwriting existing files.
"""

from __future__ import annotations

import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unicodedata

sys.path.insert(0, str(Path(__file__).resolve().parent))

from image_probe import (  # noqa: E402
    AppError,
    parse_image_bytes,
    read_dimensions,
    read_regular_bytes,
    sha256_bytes,
    sha256_file,
)


PRESETS: dict[str, tuple[int, int]] = {
    "square": (1080, 1080),
    "wide": (1280, 720),
    "feed": (1080, 1350),
    "portrait": (1080, 1920),
}
_IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}


def centered_crop(src_w: int, src_h: int, tgt_w: int, tgt_h: int) -> dict[str, int]:
    """Largest centered crop whose width:height equals the target aspect exactly."""
    factor = math.gcd(tgt_w, tgt_h)
    ratio_w = tgt_w // factor
    ratio_h = tgt_h // factor
    scale = min(src_w // ratio_w, src_h // ratio_h)
    if scale < 1:
        raise AppError(
            f"source {src_w}x{src_h} cannot hold an exact {ratio_w}:{ratio_h} crop",
            2,
        )
    crop_w = ratio_w * scale
    crop_h = ratio_h * scale
    return {
        "x": (src_w - crop_w) // 2,
        "y": (src_h - crop_h) // 2,
        "width": crop_w,
        "height": crop_h,
    }


def _upscaled(crop: dict[str, int], tgt_w: int, tgt_h: int) -> bool:
    return crop["width"] < tgt_w or crop["height"] < tgt_h


def _positive_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 1:
        raise AppError(f"{label} must be a positive integer", 2)
    return value


def _nonnegative_int(value: object, label: str) -> int:
    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise AppError(f"{label} must be a nonnegative integer", 2)
    return value


def _check_name(name: object) -> str:
    if not isinstance(name, str) or not name:
        raise AppError("export name must be a nonempty string", 2)
    if not all(char.isalnum() or char in "-_" for char in name):
        raise AppError(f"export name {name!r} must use letters, digits, hyphen, or underscore", 2)
    return name


def _bounds(crop: dict[str, int], src_w: int, src_h: int) -> None:
    right = crop["x"] + crop["width"]
    bottom = crop["y"] + crop["height"]
    if right > src_w or bottom > src_h:
        raise AppError(
            f"crop {crop['width']}x{crop['height']}+{crop['x']}+{crop['y']} exceeds source bounds {src_w}x{src_h}",
            2,
        )


def _crop_from_object(raw: object, label: str) -> dict[str, int]:
    if not isinstance(raw, dict):
        raise AppError(f"{label} must be an object", 2)
    return {
        "x": _nonnegative_int(raw.get("x"), f"{label}.x"),
        "y": _nonnegative_int(raw.get("y"), f"{label}.y"),
        "width": _positive_int(raw.get("width"), f"{label}.width"),
        "height": _positive_int(raw.get("height"), f"{label}.height"),
    }


def load_plan(path: Path, src_w: int, src_h: int) -> list[dict[str, object]]:
    """Load explicit exports. Missing crop rects become centered aspect crops."""
    raw_bytes = read_regular_bytes(path, "plan")
    try:
        data = json.loads(raw_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AppError(f"cannot read plan: {path}: {exc}", 2) from exc
    exports = data.get("exports") if isinstance(data, dict) else None
    if not isinstance(exports, list) or not exports:
        raise AppError("plan exports must be a nonempty list", 2)
    specs: list[dict[str, object]] = []
    seen: set[str] = set()
    for index, item in enumerate(exports):
        if not isinstance(item, dict):
            raise AppError(f"exports[{index}] must be an object", 2)
        name = _check_name(item.get("name"))
        norm_name = unicodedata.normalize("NFC", name).casefold()
        if norm_name in seen:
            raise AppError(f"duplicate or case-colliding export name: {name}", 2)
        seen.add(norm_name)
        width = _positive_int(item.get("width"), f"{name}.width")
        height = _positive_int(item.get("height"), f"{name}.height")
        if "crop" in item and item["crop"] is not None:
            crop = _crop_from_object(item["crop"], f"{name}.crop")
        else:
            crop = centered_crop(src_w, src_h, width, height)
        _bounds(crop, src_w, src_h)
        specs.append({
            "name": name,
            "width": width,
            "height": height,
            "crop": crop,
            "upscaled": _upscaled(crop, width, height),
        })
    return specs


def load_presets(raw: str, src_w: int, src_h: int) -> list[dict[str, object]]:
    """Build centered crops for comma-separated preset names."""
    names = [part.strip() for part in raw.split(",")]
    if not names or any(not part for part in names):
        raise AppError("presets must be a comma-separated list", 2)
    specs: list[dict[str, object]] = []
    seen: set[str] = set()
    for name in names:
        if name not in PRESETS:
            known = ", ".join(PRESETS)
            raise AppError(f"unknown preset {name!r}; expected one of: {known}", 2)
        if name in seen:
            raise AppError(f"duplicate preset: {name}", 2)
        seen.add(name)
        width, height = PRESETS[name]
        crop = centered_crop(src_w, src_h, width, height)
        _bounds(crop, src_w, src_h)
        specs.append({
            "name": name,
            "width": width,
            "height": height,
            "crop": crop,
            "upscaled": _upscaled(crop, width, height),
        })
    return specs


def _check_output_dir(path: Path) -> None:
    if path.is_symlink():
        raise AppError(f"refusing symlink output directory: {path}", 2)
    if path.exists():
        if not path.is_dir():
            raise AppError(f"output path is not a directory: {path}", 2)
        if any(path.iterdir()):
            raise AppError(f"refusing non-empty output directory: {path}", 2)
        return
    parent = path.parent
    if parent.is_symlink() or not parent.is_dir():
        raise AppError(f"output directory parent is missing: {parent}", 2)


def _suffix(path: Path, fmt: str) -> str:
    suffix = path.suffix.lower()
    if suffix in _IMAGE_SUFFIXES:
        return suffix
    if fmt == "jpeg":
        return ".jpg"
    if fmt in {"png", "webp"}:
        return f".{fmt}"
    return ".png"


def _resolve_backend(choice: str) -> str:
    if choice == "magick":
        if shutil.which("magick") is None:
            raise AppError("magick not found on PATH", 2)
        return "magick"
    if choice == "ffmpeg":
        if shutil.which("ffmpeg") is None:
            raise AppError("ffmpeg not found on PATH", 2)
        return "ffmpeg"
    if shutil.which("magick"):
        return "magick"
    if shutil.which("ffmpeg"):
        return "ffmpeg"
    raise AppError("neither magick nor ffmpeg found on PATH", 2)


def _command(backend: str, src: Path, dest: Path, crop: dict[str, int], tgt_w: int, tgt_h: int) -> list[str]:
    src_arg = str(src.resolve())
    dest_arg = str(dest.resolve())
    if backend == "magick":
        geometry = f"{crop['width']}x{crop['height']}+{crop['x']}+{crop['y']}"
        return [
            "magick",
            src_arg,
            "-crop",
            geometry,
            "+repage",
            "-resize",
            f"{tgt_w}x{tgt_h}!",
            "-strip",
            dest_arg,
        ]
    vf = f"crop={crop['width']}:{crop['height']}:{crop['x']}:{crop['y']}:exact=1,scale={tgt_w}:{tgt_h}"
    return [
        "ffmpeg",
        "-n",
        "-i",
        src_arg,
        "-vf",
        vf,
        "-map_metadata",
        "-1",
        dest_arg,
    ]


def _run_export(cmd: list[str]) -> None:
    try:
        proc = subprocess.run(cmd, capture_output=True, text=True, check=False, timeout=120)
    except (OSError, subprocess.TimeoutExpired) as exc:
        raise AppError(f"export command failed: {exc}", 1) from exc
    if proc.returncode != 0:
        detail = (proc.stderr or proc.stdout or "export command failed").strip()
        raise AppError(detail or "export command failed", 1)


def _export_record(spec: dict[str, object], staged: Path, final_dest: Path) -> dict[str, object]:
    fmt, width, height = read_dimensions(staged)
    if width != spec["width"] or height != spec["height"]:
        raise AppError(
            f"exported {spec['name']} has dimensions {width}x{height}, expected {spec['width']}x{spec['height']}",
            1,
        )
    return {
        "name": spec["name"],
        "path": str(final_dest),
        "sha256": sha256_file(staged),
        "bytes": staged.stat().st_size,
        "target": {"width": spec["width"], "height": spec["height"]},
        "actual": {"width": width, "height": height, "format": fmt},
        "crop": spec["crop"],
        "upscaled": spec["upscaled"],
    }


def _plan_record(spec: dict[str, object], dest: Path) -> dict[str, object]:
    return {
        "name": spec["name"],
        "path": str(dest),
        "target": {"width": spec["width"], "height": spec["height"]},
        "crop": spec["crop"],
        "upscaled": spec["upscaled"],
    }


def _publish_stage(stage_out: Path, out_dir: Path, filenames: list[str]) -> None:
    if not out_dir.exists():
        try:
            os.rename(stage_out, out_dir)
            return
        except OSError as exc:
            raise AppError(f"cannot publish output directory {out_dir}: {exc}", 2) from exc
    _check_output_dir(out_dir)
    linked: list[Path] = []
    try:
        for name in filenames:
            target = out_dir / name
            os.link(stage_out / name, target)
            linked.append(target)
    except OSError as exc:
        for target in linked:
            target.unlink(missing_ok=True)
        raise AppError(f"refusing overwrite during publish to {out_dir}: {exc}", 2) from exc


def export_master(
    src: Path,
    staged_src: Path,
    src_sha256: str,
    out_dir: Path,
    specs: list[dict[str, object]],
    *,
    fmt: str,
    src_w: int,
    src_h: int,
    backend_choice: str,
    dry_run: bool,
) -> dict[str, object]:
    """Validate the output directory, then print a plan or stage and publish crops."""
    _check_output_dir(out_dir)
    suffix = _suffix(src, fmt)
    planned = [(spec, f"{spec['name']}{suffix}", out_dir / f"{spec['name']}{suffix}") for spec in specs]
    source = {
        "path": str(src),
        "sha256": src_sha256,
        "width": src_w,
        "height": src_h,
        "format": fmt,
    }
    if dry_run:
        return {
            "dry_run": True,
            "source": source,
            "backend": backend_choice,
            "exports": [_plan_record(spec, dest) for spec, _, dest in planned],
        }
    backend = _resolve_backend(backend_choice)
    stage_out = Path(tempfile.mkdtemp(prefix=".export-stage-", dir=out_dir.parent))
    try:
        written: list[dict[str, object]] = []
        filenames: list[str] = []
        for spec, filename, final_dest in planned:
            crop = spec["crop"]
            if not isinstance(crop, dict):
                raise AppError("crop must be an object", 2)
            staged_dest = stage_out / filename
            _run_export(_command(backend, staged_src, staged_dest, crop, int(spec["width"]), int(spec["height"])))
            written.append(_export_record(spec, staged_dest, final_dest))
            filenames.append(filename)
        manifest = {
            "dry_run": False,
            "source": source,
            "backend": backend,
            "exports": written,
        }
        (stage_out / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8")
        filenames.append("manifest.json")
        _publish_stage(stage_out, out_dir, filenames)
        return manifest
    finally:
        if stage_out.exists():
            shutil.rmtree(stage_out, ignore_errors=True)


def main(argv: list[str] | None = None) -> int:
    """CLI entry. Exit 0 on success, 1 when an export command fails, 2 on usage or validation."""
    parser = argparse.ArgumentParser(prog="export_aspects.py", description=__doc__)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--output-dir", required=True, type=Path)
    parser.add_argument("--plan", type=Path)
    parser.add_argument("--presets", help="comma-separated: square, wide, feed, portrait")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--backend", choices=("auto", "magick", "ffmpeg"), default="auto")
    args = parser.parse_args(argv)
    try:
        if (args.plan is None) == (args.presets is None):
            raise AppError("pass exactly one of --plan or --presets", 2)
        master_bytes = read_regular_bytes(args.input, "input")
        master_sha = sha256_bytes(master_bytes)
        with tempfile.TemporaryDirectory(prefix="export-master-") as temp_dir:
            suffix = args.input.suffix.lower() if args.input.suffix.lower() in _IMAGE_SUFFIXES else ".img"
            staged_src = Path(temp_dir) / f"master{suffix}"
            staged_src.write_bytes(master_bytes)
            fmt, src_w, src_h = read_dimensions(staged_src)
            if args.plan is not None:
                specs = load_plan(args.plan, src_w, src_h)
            else:
                specs = load_presets(args.presets, src_w, src_h)
            report = export_master(
                args.input,
                staged_src,
                master_sha,
                args.output_dir,
                specs,
                fmt=fmt,
                src_w=src_w,
                src_h=src_h,
                backend_choice=args.backend,
                dry_run=args.dry_run,
            )
    except AppError as exc:
        print(f"export_aspects.py: {exc}", file=sys.stderr)
        return exc.code
    except OSError as exc:
        print(f"export_aspects.py: {exc}", file=sys.stderr)
        return 2
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
