"""Stdlib image header parsing, regular-file reading, and probe fallback."""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import struct
import subprocess


_HEADER_LIMIT = 16 * 1024 * 1024
_SOF_MARKERS = {0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7, 0xC9, 0xCA, 0xCB}


class AppError(Exception):
    """Usage, validation, or export failure with a process exit code."""

    def __init__(self, message: str, code: int) -> None:
        super().__init__(message)
        self.code = code


def read_regular_bytes(path: Path, label: str) -> bytes:
    """Read a regular non-symlink file without blocking on FIFOs."""
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise AppError(f"cannot read {label}: {path}: {exc}", 2) from exc
    try:
        if not stat.S_ISREG(os.fstat(fd).st_mode):
            raise AppError(f"cannot read {label}: not a regular file: {path}", 2)
        with os.fdopen(fd, "rb") as handle:
            fd = -1
            return handle.read()
    except OSError as exc:
        raise AppError(f"cannot read {label}: {path}: {exc}", 2) from exc
    finally:
        if fd >= 0:
            os.close(fd)


def sha256_bytes(data: bytes) -> str:
    """Return hex SHA-256 of bytes."""
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    """Return hex SHA-256 of a regular file."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        while True:
            block = handle.read(65536)
            if not block:
                break
            digest.update(block)
    return digest.hexdigest()


def parse_image_bytes(data: bytes) -> tuple[str, int, int]:
    """Return format, width, and height from PNG, JPEG, or WebP bytes."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png", *_png_size(data)
    if data[:2] == b"\xff\xd8":
        return "jpeg", *_jpeg_size(data)
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp", *_webp_size(data)
    raise ValueError("unsupported or invalid image (expected PNG, JPEG, or WebP)")


def _png_size(data: bytes) -> tuple[int, int]:
    if len(data) < 24 or data[12:16] != b"IHDR":
        raise ValueError("PNG missing IHDR header")
    width, height = struct.unpack(">II", data[16:24])
    if width < 1 or height < 1:
        raise ValueError("PNG has non-positive dimensions")
    return width, height


def _jpeg_size(data: bytes) -> tuple[int, int]:
    index = 2
    limit = len(data)
    while index + 4 <= limit:
        while index < limit and data[index] == 0xFF:
            index += 1
        if index >= limit:
            break
        marker = data[index]
        index += 1
        if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if index + 2 > limit:
            break
        seg_len = struct.unpack(">H", data[index:index + 2])[0]
        if seg_len < 2 or index + seg_len > limit:
            raise ValueError("malformed JPEG segment")
        if marker in _SOF_MARKERS:
            if seg_len < 7:
                raise ValueError("truncated JPEG SOF segment")
            height, width = struct.unpack(">HH", data[index + 3:index + 7])
            if width < 1 or height < 1:
                raise ValueError("JPEG has non-positive dimensions")
            return width, height
        index += seg_len
    raise ValueError("JPEG missing SOF dimensions")


def _webp_size(data: bytes) -> tuple[int, int]:
    if len(data) < 30:
        raise ValueError("truncated WebP header")
    chunk_id = data[12:16]
    if chunk_id == b"VP8X":
        width = 1 + int.from_bytes(data[24:27], "little")
        height = 1 + int.from_bytes(data[27:30], "little")
    elif chunk_id == b"VP8L" and data[20] == 0x2F:
        b0, b1, b2, b3 = data[21:25]
        width = 1 + (b0 | ((b1 & 0x3F) << 8))
        height = 1 + (((b1 & 0xC0) >> 6) | (b2 << 2) | ((b3 & 0x0F) << 10))
    elif chunk_id == b"VP8 " and data[23:26] == b"\x9d\x01\x2a":
        width = struct.unpack("<H", data[26:28])[0] & 0x3FFF
        height = struct.unpack("<H", data[28:30])[0] & 0x3FFF
    else:
        raise ValueError("unsupported or malformed WebP header")
    if width < 1 or height < 1:
        raise ValueError("WebP has non-positive dimensions")
    return width, height


def _probe_ffprobe(path: Path) -> tuple[int, int]:
    if shutil.which("ffprobe") is None:
        raise ValueError("ffprobe not found")
    proc = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=width,height",
            "-of",
            "json",
            str(path.resolve()),
        ],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    if proc.returncode != 0:
        raise ValueError(proc.stderr.strip() or "ffprobe failed")
    payload = json.loads(proc.stdout)
    streams = payload.get("streams") or []
    if not streams:
        raise ValueError("ffprobe returned no video stream")
    width = int(streams[0]["width"])
    height = int(streams[0]["height"])
    if width < 1 or height < 1:
        raise ValueError("ffprobe returned non-positive dimensions")
    return width, height


def _probe_magick(path: Path) -> tuple[int, int]:
    if shutil.which("magick") is None:
        raise ValueError("magick not found")
    proc = subprocess.run(
        ["magick", "identify", "-format", "%w %h", str(path.resolve())],
        capture_output=True,
        text=True,
        check=False,
        timeout=30,
    )
    if proc.returncode != 0:
        raise ValueError(proc.stderr.strip() or "magick identify failed")
    parts = proc.stdout.split()
    if len(parts) != 2:
        raise ValueError("magick identify returned unexpected output")
    width, height = int(parts[0]), int(parts[1])
    if width < 1 or height < 1:
        raise ValueError("magick identify returned non-positive dimensions")
    return width, height


def read_dimensions(path: Path) -> tuple[str, int, int]:
    """Read source dimensions from the header, then ffprobe, then magick identify."""
    with path.open("rb") as handle:
        header = handle.read(_HEADER_LIMIT)
    try:
        return parse_image_bytes(header)
    except ValueError:
        pass
    errors: list[str] = []
    for probe in (_probe_ffprobe, _probe_magick):
        try:
            width, height = probe(path)
            return "probe", width, height
        except (OSError, ValueError, subprocess.TimeoutExpired, json.JSONDecodeError) as exc:
            errors.append(str(exc))
    detail = "; ".join(errors) if errors else "unrecognized image"
    raise AppError(f"cannot read image dimensions: {path}: {detail}", 2)
