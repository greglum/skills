#!/usr/bin/env python3
"""Pure-stdlib Rec.709 color grading operations, CIE Lab transfer, and 3D .cube LUT writer.

Every op transforms an (r, g, b) float tuple in [0, 1].
Exit 0: PASS, 1: FAIL, 2: invalid invocation or UNAVAILABLE.
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import sys

LUMA = (0.2126, 0.7152, 0.0722)


def clamp01(val: float) -> float:
    return 0.0 if val < 0.0 else (1.0 if val > 1.0 else val)


def to_lin(val: float) -> float:
    return (0.0 if val < 0.0 else val) ** 2.4


def to_disp(val: float) -> float:
    return (0.0 if val < 0.0 else val) ** (1.0 / 2.4)


def luma(rgb: tuple[float, float, float]) -> float:
    return rgb[0] * LUMA[0] + rgb[1] * LUMA[1] + rgb[2] * LUMA[2]


def smoothstep(e0: float, e1: float, x: float) -> float:
    t = clamp01((x - e0) / (e1 - e0))
    return t * t * (3.0 - 2.0 * t)


def rgb_to_hsv(r: float, g: float, b: float) -> tuple[float, float, float]:
    mx = max(r, g, b)
    mn = min(r, g, b)
    d = mx - mn
    if d <= 1e-9:
        h = 0.0
    elif mx == r:
        h = 60.0 * (((g - b) / d) % 6.0)
    elif mx == g:
        h = 60.0 * ((b - r) / d + 2.0)
    else:
        h = 60.0 * ((r - g) / d + 4.0)
    s = d / mx if mx > 1e-9 else 0.0
    return h, s, mx


def hsv_to_rgb(h: float, s: float, v: float) -> tuple[float, float, float]:
    h_mod = (h % 360.0) / 60.0
    sector = int(math.floor(h_mod)) % 6
    f = h_mod - math.floor(h_mod)
    p = v * (1.0 - s)
    q = v * (1.0 - s * f)
    t = v * (1.0 - s * (1.0 - f))
    if sector == 0:
        return v, t, p
    if sector == 1:
        return q, v, p
    if sector == 2:
        return p, v, t
    if sector == 3:
        return p, q, v
    if sector == 4:
        return t, p, v
    return v, p, q


def _hue_weight(h: float, s: float, center: float, width: float, min_sat: float) -> float:
    dist = abs((h - center + 180.0) % 360.0 - 180.0)
    return (1.0 - smoothstep(width * 0.5, width, dist)) * smoothstep(min_sat, min_sat + 0.08, s)


def _mat3_inv(m: list[list[float]]) -> list[list[float]]:
    a, b, c = m[0]
    d, e, f = m[1]
    g, h, i = m[2]
    cof = [
        [e * i - f * h, -(b * i - c * h), b * f - c * e],
        [-(d * i - f * g), a * i - c * g, -(a * f - c * d)],
        [d * h - e * g, -(a * h - b * g), a * e - b * d],
    ]
    det = a * cof[0][0] + b * cof[1][0] + c * cof[2][0]
    if abs(det) < 1e-12:
        raise ValueError("singular 3x3 matrix")
    return [[v / det for v in row] for row in cof]


def _mat3_mul_vec(m: list[list[float]], v: tuple[float, float, float]) -> tuple[float, float, float]:
    return (
        m[0][0] * v[0] + m[0][1] * v[1] + m[0][2] * v[2],
        m[1][0] * v[0] + m[1][1] * v[1] + m[1][2] * v[2],
        m[2][0] * v[0] + m[2][1] * v[1] + m[2][2] * v[2],
    )


def _mat3_mul(a: list[list[float]], b: list[list[float]]) -> list[list[float]]:
    return [
        [sum(a[i][k] * b[k][j] for k in range(3)) for j in range(3)]
        for i in range(3)
    ]


def _primaries_matrix(primaries: list[tuple[float, float]], white: tuple[float, float] = (0.3127, 0.3290)) -> list[list[float]]:
    def xyz(x: float, y: float) -> tuple[float, float, float]:
        return x / y, 1.0, (1.0 - x - y) / y

    cols = [xyz(px, py) for px, py in primaries]
    p = [[cols[j][i] for j in range(3)] for i in range(3)]
    scale = _mat3_mul_vec(_mat3_inv(p), xyz(*white))
    return [[p[i][j] * scale[j] for j in range(3)] for i in range(3)]


_SG3C_TO_709 = _mat3_mul(
    _mat3_inv(_primaries_matrix([(0.640, 0.330), (0.300, 0.600), (0.150, 0.060)])),
    _primaries_matrix([(0.766, 0.275), (0.225, 0.800), (0.089, -0.087)]),
)

_RGB_TO_XYZ = (
    (0.4124, 0.3576, 0.1805),
    (0.2126, 0.7152, 0.0722),
    (0.0193, 0.1192, 0.9505),
)
_WHITE = (
    sum(_RGB_TO_XYZ[0]),
    sum(_RGB_TO_XYZ[1]),
    sum(_RGB_TO_XYZ[2]),
)
_XYZ_TO_RGB = _mat3_inv([list(row) for row in _RGB_TO_XYZ])


def rgb_to_lab(rgb: tuple[float, float, float]) -> tuple[float, float, float]:
    """Convert display Rec.709 RGB in [0, 1] to D65 CIE Lab."""
    lr, lg, lb = to_lin(clamp01(rgb[0])), to_lin(clamp01(rgb[1])), to_lin(clamp01(rgb[2]))
    x = (lr * _RGB_TO_XYZ[0][0] + lg * _RGB_TO_XYZ[0][1] + lb * _RGB_TO_XYZ[0][2]) / _WHITE[0]
    y = (lr * _RGB_TO_XYZ[1][0] + lg * _RGB_TO_XYZ[1][1] + lb * _RGB_TO_XYZ[1][2]) / _WHITE[1]
    z = (lr * _RGB_TO_XYZ[2][0] + lg * _RGB_TO_XYZ[2][1] + lb * _RGB_TO_XYZ[2][2]) / _WHITE[2]
    fx = x ** (1.0 / 3.0) if x > 0.008856 else 7.787 * x + 16.0 / 116.0
    fy = y ** (1.0 / 3.0) if y > 0.008856 else 7.787 * y + 16.0 / 116.0
    fz = z ** (1.0 / 3.0) if z > 0.008856 else 7.787 * z + 16.0 / 116.0
    return 116.0 * fy - 16.0, 500.0 * (fx - fy), 200.0 * (fy - fz)


def lab_to_rgb(lab: tuple[float, float, float]) -> tuple[float, float, float]:
    """Convert D65 CIE Lab back to display Rec.709 RGB."""
    fy = (lab[0] + 16.0) / 116.0
    fx = fy + lab[1] / 500.0
    fz = fy - lab[2] / 200.0
    x = (fx ** 3 if fx > 0.2069 else (fx - 16.0 / 116.0) / 7.787) * _WHITE[0]
    y = (fy ** 3 if fy > 0.2069 else (fy - 16.0 / 116.0) / 7.787) * _WHITE[1]
    z = (fz ** 3 if fz > 0.2069 else (fz - 16.0 / 116.0) / 7.787) * _WHITE[2]
    r, g, b = _mat3_mul_vec(_XYZ_TO_RGB, (x, y, z))
    return to_disp(max(0.0, r)), to_disp(max(0.0, g)), to_disp(max(0.0, b))


def op_highlight_rolloff(rgb: tuple[float, float, float], knee: float = 0.8) -> tuple[float, float, float]:
    out = []
    for ch in rgb:
        y = max(0.0, ch)
        if y > knee:
            y = knee + (1.0 - knee) * math.tanh((y - knee) / (1.0 - knee))
        out.append(y)
    return out[0], out[1], out[2]


def op_decode_log(rgb: tuple[float, float, float], curve: str = "slog3", exposure: float = 0.0, knee: float = 0.8) -> tuple[float, float, float]:
    if curve != "slog3":
        raise ValueError(f"unsupported log curve {curve!r} (supported: slog3)")
    lin = []
    for ch in rgb:
        c = clamp01(ch) * 1023.0
        if c >= 171.2102946929:
            lin.append((10.0 ** ((c - 420.0) / 261.5)) * 0.19 - 0.01)
        else:
            lin.append((c - 95.0) * 0.01125 / (171.2102946929 - 95.0))
    gain = 2.0 ** exposure
    r, g, b = _mat3_mul_vec(_SG3C_TO_709, (lin[0], lin[1], lin[2]))
    disp = (to_disp(max(0.0, r) * gain), to_disp(max(0.0, g) * gain), to_disp(max(0.0, b) * gain))
    return op_highlight_rolloff(disp, knee)


def op_white_balance(rgb: tuple[float, float, float], temp: float = 0.0, tint: float = 0.0) -> tuple[float, float, float]:
    return (
        to_disp(to_lin(rgb[0]) * (1.0 + temp)),
        to_disp(to_lin(rgb[1]) * (1.0 - tint)),
        to_disp(to_lin(rgb[2]) * (1.0 - temp)),
    )


def op_exposure(rgb: tuple[float, float, float], stops: float = 0.0) -> tuple[float, float, float]:
    gain = 2.0 ** stops
    return to_disp(to_lin(rgb[0]) * gain), to_disp(to_lin(rgb[1]) * gain), to_disp(to_lin(rgb[2]) * gain)


def op_cdl(rgb: tuple[float, float, float], slope=(1.0, 1.0, 1.0), offset=(0.0, 0.0, 0.0), power=(1.0, 1.0, 1.0)) -> tuple[float, float, float]:
    return tuple(
        max(0.0, rgb[i] * slope[i] + offset[i]) ** power[i]
        for i in range(3)
    )


def op_contrast(rgb: tuple[float, float, float], amount: float = 0.0, pivot: float = 0.45) -> tuple[float, float, float]:
    out = []
    for ch in rgb:
        y = clamp01(ch)
        if y < pivot:
            out.append(pivot * ((y / pivot) ** (1.0 + amount)))
        else:
            out.append(1.0 - (1.0 - pivot) * (((1.0 - y) / (1.0 - pivot)) ** (1.0 + amount)))
    return out[0], out[1], out[2]


def op_levels(rgb: tuple[float, float, float], black: float = 0.0, white: float = 1.0) -> tuple[float, float, float]:
    span = white - black
    return black + span * rgb[0], black + span * rgb[1], black + span * rgb[2]


def op_saturation(rgb: tuple[float, float, float], amount: float = 1.0) -> tuple[float, float, float]:
    lum = luma(rgb)
    return lum + (rgb[0] - lum) * amount, lum + (rgb[1] - lum) * amount, lum + (rgb[2] - lum) * amount


def op_vibrance(rgb: tuple[float, float, float], amount: float = 0.0) -> tuple[float, float, float]:
    _, s, _ = rgb_to_hsv(clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2]))
    lum = luma(rgb)
    scale = 1.0 + amount * (1.0 - s)
    return lum + (rgb[0] - lum) * scale, lum + (rgb[1] - lum) * scale, lum + (rgb[2] - lum) * scale


def op_split_tone(rgb: tuple[float, float, float], shadows=(0.0, 0.0, 0.0), highlights=(0.0, 0.0, 0.0), balance: float = 0.5) -> tuple[float, float, float]:
    lum = luma((clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2])))
    ws = 1.0 - smoothstep(0.0, max(1e-6, balance * 2.0), lum)
    wh = smoothstep(balance * 0.6, 1.0, lum)
    return tuple(rgb[i] + ws * shadows[i] + wh * highlights[i] for i in range(3))


def op_hue_shift(
    rgb: tuple[float, float, float],
    center: float,
    width: float,
    shift: float = 0.0,
    sat: float = 1.0,
    val: float = 1.0,
    min_sat: float = 0.05,
    sat_floor: float = 0.0,
    max_val: float | None = None,
) -> tuple[float, float, float]:
    xc = (clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2]))
    h, s, v = rgb_to_hsv(*xc)
    w = _hue_weight(h, s, center, width, min_sat)
    if max_val is not None:
        w *= 1.0 - smoothstep(max_val, max_val + 0.08, v)
    full = hsv_to_rgb(h + shift, clamp01(max(s * sat, sat_floor)), clamp01(v * val))
    return xc[0] + w * (full[0] - xc[0]), xc[1] + w * (full[1] - xc[1]), xc[2] + w * (full[2] - xc[2])


def op_mono(rgb: tuple[float, float, float], weights=(0.2126, 0.7152, 0.0722), tint=(0.0, 0.0, 0.0)) -> tuple[float, float, float]:
    total = sum(weights)
    w = [x / total for x in weights]
    xc = (clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2]))
    lum = xc[0] * w[0] + xc[1] * w[1] + xc[2] * w[2]
    mid_mask = 1.0 - abs(2.0 * lum - 1.0)
    return lum + tint[0] * mid_mask, lum + tint[1] * mid_mask, lum + tint[2] * mid_mask


def op_duotone(rgb: tuple[float, float, float], shadows, highlights, mid=None, contrast: float = 0.0) -> tuple[float, float, float]:
    lum_base = luma((clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2])))
    lum = op_contrast((lum_base, lum_base, lum_base), contrast)[0]
    if mid is None:
        return tuple(shadows[i] + (highlights[i] - shadows[i]) * lum for i in range(3))
    if lum < 0.5:
        t = lum * 2.0
        return tuple(shadows[i] + (mid[i] - shadows[i]) * t for i in range(3))
    t = lum * 2.0 - 1.0
    return tuple(mid[i] + (highlights[i] - mid[i]) * t for i in range(3))


def op_match(rgb: tuple[float, float, float], stats_data: dict, strength: float = 1.0) -> tuple[float, float, float]:
    lab = rgb_to_lab(rgb)
    sm, ss = stats_data["src_mean"], stats_data["src_std"]
    rm, rs = stats_data["ref_mean"], stats_data["ref_std"]
    mapped = tuple((lab[i] - sm[i]) * (rs[i] / max(ss[i], 1e-6)) + rm[i] for i in range(3))
    out = lab_to_rgb(mapped)
    xc = (clamp01(rgb[0]), clamp01(rgb[1]), clamp01(rgb[2]))
    return tuple(xc[i] + strength * (out[i] - xc[i]) for i in range(3))


OPS = {
    "decode_log": op_decode_log,
    "white_balance": op_white_balance,
    "exposure": op_exposure,
    "cdl": op_cdl,
    "contrast": op_contrast,
    "levels": op_levels,
    "saturation": op_saturation,
    "vibrance": op_vibrance,
    "split_tone": op_split_tone,
    "hue_shift": op_hue_shift,
    "mono": op_mono,
    "duotone": op_duotone,
    "match": op_match,
    "highlight_rolloff": op_highlight_rolloff,
}


def load_looks(path: str | Path) -> tuple[dict, Path]:
    """Load a looks JSON file, skipping underscore metadata keys."""
    resolved = Path(path).resolve(strict=True)
    raw = json.loads(resolved.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError("looks file must be a JSON object")
    return {k: v for k, v in raw.items() if not k.startswith("_")}, resolved.parent


def _resolve_ops(ops: list[dict], base_dir: Path) -> list[tuple]:
    compiled = []
    stats_cache: dict[Path, dict] = {}
    for step in ops:
        name = step.get("op")
        if name not in OPS:
            raise ValueError(f"unknown color op: {name!r}")
        args = {k: v for k, v in step.items() if k != "op"}
        if name == "match":
            stat_path = Path(args.pop("stats"))
            if not stat_path.is_absolute():
                stat_path = base_dir / stat_path
            stat_path = stat_path.resolve()
            if stat_path not in stats_cache:
                if not stat_path.is_file():
                    raise FileNotFoundError(str(stat_path))
                stats_cache[stat_path] = json.loads(stat_path.read_text(encoding="utf-8"))
            args["stats_data"] = stats_cache[stat_path]
        compiled.append((OPS[name], args))
    return compiled


def apply_ops(rgb: tuple[float, float, float], ops: list[dict], base_dir: Path | None = None) -> tuple[float, float, float]:
    """Evaluate a sequence of color ops on a single Rec.709 RGB tuple."""
    compiled = _resolve_ops(ops, base_dir or Path.cwd())
    cur = rgb
    for fn, kwargs in compiled:
        cur = fn(cur, **kwargs)
    return clamp01(cur[0]), clamp01(cur[1]), clamp01(cur[2])


def write_cube(
    path: str | Path,
    look: dict,
    size: int = 33,
    base_dir: Path | None = None,
    force: bool = False,
) -> Path:
    """Bake a look's per-pixel ops into a 3D .cube LUT file."""
    if size < 2 or size > 65:
        raise ValueError(f"LUT size must be between 2 and 65, got {size}")
    out_path = Path(path).resolve()
    if out_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out_path} (pass --force)")
    compiled = _resolve_ops(look.get("ops", []), base_dir or Path.cwd())
    grid = [i / (size - 1) for i in range(size)]
    lines = [f'TITLE "{look.get("name", out_path.stem)}"\n', f"LUT_3D_SIZE {size}\n"]
    for b in grid:
        for g in grid:
            for r in grid:
                cur = (r, g, b)
                for fn, kwargs in compiled:
                    cur = fn(cur, **kwargs)
                lines.append(f"{clamp01(cur[0]):.6f} {clamp01(cur[1]):.6f} {clamp01(cur[2]):.6f}\n")
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text("".join(lines), encoding="utf-8")
    return out_path


def finish_filters(look: dict) -> list[str]:
    """Build FFmpeg spatial finishing filters (halation, vignette, luma-only grain)."""
    filters = []
    if look.get("halation"):
        h = look["halation"]
        r, g, b = h.get("color", (1.0, 0.3, 0.1))
        thresh = h.get("threshold", 0.72)
        sigma = h.get("sigma", 16)
        opacity = h.get("opacity", 0.6)
        filters.append(
            f"format=gbrp,split[base][hl];"
            f"[hl]curves=all='0/0 {thresh}/0 1/1',gblur=sigma={sigma},"
            f"colorchannelmixer=rr={r}:rg=0:rb=0:gr={g}:gg=0:gb=0:br={b}:bg=0:bb=0[glow];"
            f"[base][glow]blend=all_mode=screen:all_opacity={opacity}"
        )
    if look.get("vignette"):
        filters.append(f"vignette=angle={look['vignette']}:mode=forward")
    if look.get("grain"):
        filters.append(f"format=yuv444p,noise=c0s={look['grain']}:c0f=t")
    return filters


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("looks", type=Path, help="Path to looks.json")
    parser.add_argument("lut_dir", type=Path, help="Output directory for .cube LUT files")
    parser.add_argument("--size", type=int, default=33, help="3D LUT grid size (default 33)")
    parser.add_argument("--only", default="", help="Comma-separated look keys to export")
    parser.add_argument("--force", action="store_true", help="Overwrite existing .cube files")
    args = parser.parse_args(argv)

    try:
        looks, base_dir = load_looks(args.looks)
        if args.only:
            keep = {k.strip() for k in args.only.split(",") if k.strip()}
            looks = {k: v for k, v in looks.items() if k in keep}
        written = []
        for key, look in looks.items():
            cube_path = write_cube(args.lut_dir / f"{key}.cube", look, size=args.size, base_dir=base_dir, force=args.force)
            written.append(str(cube_path))
        print(json.dumps({"status": "PASS", "written": written}, indent=2))
        return 0
    except FileExistsError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
