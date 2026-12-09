"""Minimal stdlib PNG decoder and TOCTOU-safe file I/O helpers for web-app-design."""

from __future__ import annotations

import os
from pathlib import Path
import secrets
import stat
import struct
import sys
import zlib

MAX_PNG_BYTES = 32 * 1024 * 1024
MAX_PIXEL_COUNT = 3840 * 2160 * 2
PNG_SIG = b"\x89PNG\r\n\x1a\n"
CHANNELS_BY_TYPE = {0: 1, 2: 3, 4: 2, 6: 4}
SUPPORTED_CRITICAL = {b"IHDR", b"IDAT", b"IEND"}
SRGB_GAMMA = 45455
SRGB_CHRM = (31270, 32900, 64000, 33000, 30000, 60000, 15000, 6000)
SRGB_CICP = (1, 13, 0, 1)
ALPHA_OPAQUE = 255
ALPHA_VISIBLE = 16
EDGE_CONTACT_MIN_SHARE = 0.05


def read_regular_bytes(path: Path, limit: int) -> bytes:
    """Read a regular non-symlink file without blocking on FIFOs."""
    if path.is_symlink():
        raise ValueError(f"refusing symbolic link: {path}")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    fd = os.open(path, flags)
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            raise ValueError(f"expected regular file: {path}")
        if st.st_size > limit:
            raise ValueError(f"file exceeds {limit} byte limit: {path}")
        with os.fdopen(fd, "rb") as fh:
            fd = -1
            data = fh.read(limit + 1)
    finally:
        if fd >= 0:
            os.close(fd)
    if len(data) > limit:
        raise ValueError(f"file exceeds {limit} byte limit: {path}")
    return data


def _normalize_darwin_root(abs_path: Path) -> Path:
    if sys.platform != "darwin":
        return abs_path
    parts = abs_path.parts
    if len(parts) >= 2 and parts[0] == "/" and parts[1] in ("var", "tmp", "etc"):
        top = Path("/") / parts[1]
        if top.is_symlink() and os.readlink(top) == f"private/{parts[1]}":
            return Path("/private") / parts[1] / Path(*parts[2:])
    return abs_path


def _open_verified_parent(out_path: Path) -> tuple[int, str]:
    abs_path = _normalize_darwin_root(Path(os.path.abspath(str(out_path))))
    name = abs_path.name
    if not name or name in (".", ".."):
        raise ValueError(f"invalid output filename: {out_path}")
    dir_flags = os.O_RDONLY | getattr(os, "O_DIRECTORY", 0) | getattr(os, "O_NOFOLLOW", 0)
    cur_fd = os.open("/", os.O_RDONLY | getattr(os, "O_DIRECTORY", 0))
    try:
        for part in abs_path.parent.parts[1:]:
            try:
                next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
            except FileNotFoundError:
                try:
                    os.mkdir(part, 0o755, dir_fd=cur_fd)
                except FileExistsError:
                    pass
                try:
                    next_fd = os.open(part, dir_flags, dir_fd=cur_fd)
                except OSError as exc:
                    raise ValueError(f"refusing symlink or non-directory parent component {part!r}: {out_path}") from exc
            except OSError as exc:
                raise ValueError(f"refusing symlink or non-directory parent component {part!r}: {out_path}") from exc
            os.close(cur_fd)
            cur_fd = next_fd
        return cur_fd, name
    except Exception:
        os.close(cur_fd)
        raise


def write_text_safe(out_path: Path, content: str, *, force: bool, _before_publish=None) -> None:
    """Write text atomically to a verified parent directory without leaving partial files."""
    if out_path.is_symlink():
        raise ValueError(f"refusing symbolic link output: {out_path}")
    parent_fd, name = _open_verified_parent(out_path)
    payload = content.encode("utf-8")
    nofollow = getattr(os, "O_NOFOLLOW", 0)
    tmp_name = f".{name}.{os.getpid()}.{secrets.token_hex(6)}.tmp"
    fd = -1
    try:
        try:
            existing = os.lstat(name, dir_fd=parent_fd)
            if not force:
                raise FileExistsError(f"refusing to overwrite {out_path} (pass --force)")
            if stat.S_ISLNK(existing.st_mode) or not stat.S_ISREG(existing.st_mode):
                raise ValueError(f"refusing to overwrite symlink or non-regular path: {out_path}")
        except FileNotFoundError:
            pass

        fd = os.open(tmp_name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | nofollow, 0o644, dir_fd=parent_fd)
        with os.fdopen(fd, "wb") as fh:
            fd = -1
            fh.write(payload)
        if _before_publish is not None:
            _before_publish()
        if not force:
            try:
                os.link(tmp_name, name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            except FileExistsError as exc:
                raise FileExistsError(f"refusing to overwrite {out_path} (pass --force)") from exc
        else:
            os.replace(tmp_name, name, src_dir_fd=parent_fd, dst_dir_fd=parent_fd)
            tmp_name = ""
    finally:
        if fd >= 0:
            os.close(fd)
        if tmp_name:
            try:
                os.unlink(tmp_name, dir_fd=parent_fd)
            except OSError:
                pass
        os.close(parent_fd)


def paeth_predict(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
    return a if (pa <= pb and pa <= pc) else (b if pb <= pc else c)


def _inflate_bounded(idat_parts: list[bytes], expected: int) -> bytes:
    decompressor = zlib.decompressobj()
    out = bytearray()
    for chunk in idat_parts:
        remaining = expected - len(out)
        piece = decompressor.decompress(chunk, remaining + 1)
        out.extend(piece)
        if len(out) > expected or decompressor.unconsumed_tail:
            raise ValueError(f"PNG image data exceeds expected {expected} inflated bytes")
    tail = decompressor.flush(1)
    if tail or len(out) != expected or not decompressor.eof or decompressor.unused_data:
        raise ValueError(f"decompressed PNG size {len(out)} does not match expected {expected}")
    return bytes(out)


def _unfilter_scanlines(raw: bytes, width: int, height: int, spp: int) -> bytearray:
    stride = width * spp
    unfiltered = bytearray(height * stride)
    for y in range(height):
        src_off = y * (1 + stride)
        flt, row_start, dst_off, prev_off = raw[src_off], src_off + 1, y * stride, (y - 1) * stride
        if flt == 0 or (flt == 2 and y == 0):
            unfiltered[dst_off:dst_off + stride] = raw[row_start:row_start + stride]
        elif flt in (1, 2, 3, 4):
            for i in range(stride):
                left = unfiltered[dst_off + i - spp] if i >= spp else 0
                up = unfiltered[prev_off + i] if y > 0 else 0
                up_left = unfiltered[prev_off + i - spp] if (y > 0 and i >= spp) else 0
                pred = (
                    left if flt == 1
                    else up if flt == 2
                    else ((left + up) >> 1) if flt == 3
                    else paeth_predict(left, up, up_left)
                )
                unfiltered[dst_off + i] = (raw[row_start + i] + pred) & 0xFF
        else:
            raise ValueError(f"unsupported PNG scanline filter {flt}")
    return unfiltered


def decode_png(path: Path) -> tuple[int, int, bool, bytearray]:
    """Decode an 8-bit non-interlaced sRGB-compatible PNG (types 0, 2, 4, 6) safely."""
    data = read_regular_bytes(path, MAX_PNG_BYTES)
    if len(data) < 33 or data[:8] != PNG_SIG:
        raise ValueError(f"invalid or truncated PNG file: {path}")
    pos, ihdr, idat_parts = 8, None, []
    saw_idat = idat_closed = saw_iend = saw_srgb = saw_iccp = False
    cicp_vals: tuple[int, ...] | None = None
    gamma_val: int | None = None
    chrm_vals: tuple[int, ...] | None = None
    while pos + 12 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        end = pos + 8 + length
        if end + 4 > len(data):
            raise ValueError(f"truncated PNG chunk {ctype!r}")
        body = data[pos + 8:end]
        if (zlib.crc32(ctype + body) & 0xFFFFFFFF) != struct.unpack(">I", data[end:end + 4])[0]:
            raise ValueError(f"corrupt PNG CRC in chunk {ctype!r}")
        if ihdr is None:
            if ctype != b"IHDR" or len(body) != 13:
                raise ValueError("PNG must begin with a valid 13-byte IHDR chunk")
            ihdr = struct.unpack(">IIBBBBB", body)
        elif ctype == b"IHDR":
            raise ValueError("duplicate PNG IHDR chunk")
        elif ctype == b"IDAT":
            if idat_closed:
                raise ValueError("non-contiguous PNG IDAT chunks")
            saw_idat = True
            idat_parts.append(body)
        elif ctype == b"IEND":
            if length != 0:
                raise ValueError("non-empty PNG IEND chunk")
            saw_iend = True
            pos = end + 4
            break
        elif ctype == b"tRNS":
            raise ValueError("PNG tRNS transparency chunk is not supported; convert to explicit RGBA")
        elif ctype == b"sRGB":
            if saw_srgb:
                raise ValueError("duplicate PNG sRGB chunk")
            if len(body) != 1 or body[0] > 3:
                raise ValueError("invalid PNG sRGB chunk")
            saw_srgb = True
        elif ctype == b"iCCP":
            saw_iccp = True
        elif ctype == b"cICP":
            if cicp_vals is not None:
                raise ValueError("duplicate PNG cICP chunk")
            if len(body) != 4:
                raise ValueError("invalid PNG cICP chunk")
            cicp_vals = struct.unpack(">BBBB", body)
            if cicp_vals != SRGB_CICP:
                raise ValueError(f"non-sRGB PNG cICP={cicp_vals}; convert capture to sRGB")
        elif ctype == b"gAMA":
            if gamma_val is not None:
                raise ValueError("duplicate PNG gAMA chunk")
            if len(body) != 4:
                raise ValueError("invalid PNG gAMA chunk")
            gamma_val = struct.unpack(">I", body)[0]
        elif ctype == b"cHRM":
            if chrm_vals is not None:
                raise ValueError("duplicate PNG cHRM chunk")
            if len(body) != 32:
                raise ValueError("invalid PNG cHRM chunk")
            chrm_vals = struct.unpack(">8I", body)
        else:
            if saw_idat:
                idat_closed = True
            if (ctype[0] & 0x20) == 0 and ctype not in SUPPORTED_CRITICAL:
                raise ValueError(f"unsupported critical PNG chunk {ctype!r}")
        pos = end + 4
    if ihdr is None or not saw_iend or not idat_parts or pos != len(data):
        raise ValueError(f"incomplete or trailing PNG data: {path}")
    if saw_iccp:
        raise ValueError("embedded ICC PNG color profile cannot be evaluated safely as sRGB")
    if cicp_vals is not None and cicp_vals != SRGB_CICP:
        raise ValueError(f"non-sRGB PNG cICP={cicp_vals}; convert capture to sRGB")
    if not saw_srgb and cicp_vals != SRGB_CICP:
        if gamma_val is not None and abs(gamma_val - SRGB_GAMMA) > 200:
            raise ValueError(f"non-sRGB PNG gamma gAMA={gamma_val}; convert capture to sRGB")
        if chrm_vals is not None and any(abs(a - b) > 100 for a, b in zip(chrm_vals, SRGB_CHRM)):
            raise ValueError("non-sRGB PNG chromaticity cHRM; convert capture to sRGB")
    width, height, bit_depth, color_type, comp, flt_method, interlace = ihdr
    if width < 1 or height < 1 or width * height > MAX_PIXEL_COUNT:
        raise ValueError(f"invalid PNG dimensions {width}x{height}")
    if bit_depth != 8 or color_type not in CHANNELS_BY_TYPE:
        raise ValueError(f"only 8-bit grayscale/RGB/GA/RGBA PNGs are supported (depth={bit_depth}, type={color_type})")
    if comp != 0 or flt_method != 0 or interlace != 0:
        raise ValueError("interlaced or non-standard PNG compression/filter methods are not supported")
    spp = CHANNELS_BY_TYPE[color_type]
    raw = _inflate_bounded(idat_parts, height * (1 + width * spp))
    buf = _unfilter_scanlines(raw, width, height, spp)
    if color_type == 6:
        return width, height, True, buf
    total = width * height
    rgba = bytearray(total * 4)
    for i in range(total):
        d = i * 4
        if color_type == 2:
            s = i * 3
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = buf[s], buf[s + 1], buf[s + 2], 255
        elif color_type == 0:
            g = buf[i]
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = g, g, g, 255
        else:
            s = i * 2
            g = buf[s]
            rgba[d], rgba[d + 1], rgba[d + 2], rgba[d + 3] = g, g, g, buf[s + 1]
    return width, height, color_type == 4, rgba


def _opaque_edge_runs_pct(opaque_counts: list[int], required_span: int) -> list[list[float]]:
    runs, start, total = [], -1, len(opaque_counts)
    for idx, cnt in enumerate(opaque_counts):
        if required_span > 0 and cnt == required_span:
            start = idx if start == -1 else start
        elif start != -1:
            runs.append([round(100.0 * start / total, 2), round(100.0 * idx / total, 2)])
            start = -1
    if start != -1:
        runs.append([round(100.0 * start / total, 2), 100.0])
    return runs


def inspect_alpha_bounds(image_path: Path) -> dict:
    """Measure transparent share, outermost 1px edge contact, visible bounds, and 100 percent opaque wipe bands."""
    width, height, has_alpha, rgba = decode_png(image_path)
    if not has_alpha:
        raise ValueError(f"RGBA image required for alpha inspection: {image_path}")
    col_opaque, row_opaque = [0] * width, [0] * height
    transparent_px, min_x, min_y, max_x, max_y = 0, width, height, -1, -1
    edge_hits = {"left": 0, "right": 0, "top": 0, "bottom": 0}
    for y in range(height):
        row = y * width * 4
        for x in range(width):
            a = rgba[row + x * 4 + 3]
            transparent_px += (a == 0)
            if a >= ALPHA_VISIBLE:
                min_x, max_x = min(min_x, x), max(max_x, x)
                min_y, max_y = min(min_y, y), max(max_y, y)
                edge_hits["left"] += (x == 0)
                edge_hits["right"] += (x == width - 1)
                edge_hits["top"] += (y == 0)
                edge_hits["bottom"] += (y == height - 1)
            if a >= ALPHA_OPAQUE:
                col_opaque[x] += 1
                row_opaque[y] += 1
    edge_contact = [
        side for side, denom in (("left", height), ("right", height), ("top", width), ("bottom", width))
        if denom > 0 and (edge_hits[side] / denom) >= EDGE_CONTACT_MIN_SHARE
    ]
    wipe_x, wipe_y = _opaque_edge_runs_pct(col_opaque, height), _opaque_edge_runs_pct(row_opaque, width)
    vis_bounds = None if max_x < 0 else [min_x, min_y, max_x + 1, max_y + 1]
    return {
        "status": "PASS", "image": str(image_path.resolve()), "dimensions": [width, height],
        "transparent_pct": round(100.0 * transparent_px / (width * height), 2),
        "edge_contact": edge_contact, "floating_island": not edge_contact, "visible_bounds_px": vis_bounds,
        "visible_x_span_pct": None if vis_bounds is None else [round(100.0 * min_x / width, 2), round(100.0 * (max_x + 1) / width, 2)],
        "visible_y_span_pct": None if vis_bounds is None else [round(100.0 * min_y / height, 2), round(100.0 * (max_y + 1) / height, 2)],
        "opaque_wipe_x_bands_pct": wipe_x, "opaque_wipe_y_bands_pct": wipe_y,
        "widest_opaque_wipe_x_band_pct": max(wipe_x, key=lambda p: p[1] - p[0]) if wipe_x else None,
        "widest_opaque_wipe_y_band_pct": max(wipe_y, key=lambda p: p[1] - p[0]) if wipe_y else None,
    }
