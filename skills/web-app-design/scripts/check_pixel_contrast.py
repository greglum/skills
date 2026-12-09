#!/usr/bin/env python3
"""Audit rendered WCAG 2.1 text contrast screening and RGBA geometry bounds in stdlib Python.

Streams pixel luminance and 1000-bin-per-unit contrast histograms in constant ~80 KiB RAM per
metric accumulator, reports unrounded min_ratio + min_ratio_xy, requires explicit coordinate
units (--units px|norm, --scale, --crop-x/y), propagates composite subcell ambiguity, and checks
100 percent opaque wipe bands. Exit 0: PASS, 1: FAIL, 2: UNAVAILABLE or invalid input.
"""

from __future__ import annotations

import argparse
from array import array
import json
import math
from pathlib import Path
import sys
import zlib

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

from png_decode import decode_png, inspect_alpha_bounds, read_regular_bytes, write_text_safe

MAX_JSON_BYTES = 1024 * 1024
LARGE_BOLD_PX = 14.0 * 96.0 / 72.0
LARGE_NORMAL_PX = 24.0
FG_MATCH_TOL = 24
MAX_COMPOSITE_INK_SHARE = 0.22
WARN_COMPOSITE_INK_SHARE = 0.08
NAMED_WEIGHTS = {"normal": 400.0, "bold": 700.0}
HIST_BINS = 20001

_LIN_LUT = tuple(
    (i / 255.0) / 12.92 if (i / 255.0) <= 0.04045 else (((i / 255.0) + 0.055) / 1.055) ** 2.4
    for i in range(256)
)


def _rgb_luma(r: int, g: int, b: int) -> float:
    return 0.2126 * _LIN_LUT[r] + 0.7152 * _LIN_LUT[g] + 0.0722 * _LIN_LUT[b]


def _wcag_ratio(l1: float, l2: float) -> float:
    return (max(l1, l2) + 0.05) / (min(l1, l2) + 0.05)


def _parse_num(raw: object, label: str, lo: float = -math.inf, hi: float = math.inf, gt: bool = False) -> float:
    if isinstance(raw, bool) or raw is None:
        raise ValueError(f"invalid {label}: {raw!r}")
    text = str(raw).strip()
    try:
        val = float(text) if text else math.nan
    except ValueError:
        val = math.nan
    if not math.isfinite(val) or (val <= lo if gt else val < lo) or val > hi:
        raise ValueError(f"invalid {label}: {raw!r}")
    return val


def parse_css_color(raw: object) -> tuple[int, int, int, float]:
    """Parse hex (#rgb/#rgba/#rrggbb/#rrggbbaa) or rgb()/rgba() CSS colors."""
    if not isinstance(raw, str):
        raise ValueError(f"unsupported CSS color format: {raw!r}")
    text = raw.strip()
    if text.startswith("#"):
        digits = text[1:]
        if len(digits) not in (3, 4, 6, 8) or not all(c in "0123456789abcdefABCDEF" for c in digits):
            raise ValueError(f"unsupported CSS color format: {raw!r}")
        if len(digits) in (3, 4):
            digits = "".join(c * 2 for c in digits)
        alpha = int(digits[6:8], 16) / 255.0 if len(digits) == 8 else 1.0
        return int(digits[0:2], 16), int(digits[2:4], 16), int(digits[4:6], 16), alpha
    low = text.lower()
    if (low.startswith("rgb(") or low.startswith("rgba(")) and low.endswith(")"):
        parts = [p.strip() for p in text[text.index("(") + 1:-1].split(",")]
        if len(parts) not in (3, 4):
            raise ValueError(f"unsupported CSS color format: {raw!r}")
        r = round(_parse_num(parts[0], "red channel", 0.0, 255.0))
        g = round(_parse_num(parts[1], "green channel", 0.0, 255.0))
        b = round(_parse_num(parts[2], "blue channel", 0.0, 255.0))
        a = _parse_num(parts[3], "alpha", 0.0, 1.0) if len(parts) == 4 else 1.0
        return r, g, b, a
    raise ValueError(f"unsupported CSS color format: {raw!r}")


def _parse_optional_num(region: dict, default: float, label: str, lo: float = -math.inf, hi: float = math.inf, gt: bool = False, *keys: str) -> float:
    vals: list[float] = []
    for key in keys:
        if region.get(key) is not None:
            vals.append(_parse_num(region[key], label, lo, hi, gt=gt))
    if len(set(vals)) > 1:
        raise ValueError(f"conflicting {label} values across {keys}")
    return vals[0] if vals else default


def _resolve_box_pixels(
    region: dict, img_w: int, img_h: int, *, default_units: str, scale: float, crop_x: float, crop_y: float,
    strict_min: bool = False,
) -> tuple[int, int, int, int]:
    units = str(region.get("units") or default_units).strip().lower()
    if units not in ("px", "norm"):
        raise ValueError(f"unsupported box units {units!r}; expected 'px' or 'norm'")
    box_scale = _parse_optional_num(region, scale, "scale", 0.0, math.inf, True, "scale")
    box_crop_x = _parse_optional_num(region, crop_x, "cropX", -math.inf, math.inf, False, "cropX", "crop_x")
    box_crop_y = _parse_optional_num(region, crop_y, "cropY", -math.inf, math.inf, False, "cropY", "crop_y")
    if all(k in region for k in ("x0", "y0", "x1", "y1")):
        x0, y0, x1, y1 = (_parse_num(region[k], k) for k in ("x0", "y0", "x1", "y1"))
        if x1 <= x0 or y1 <= y0:
            raise ValueError(f"invalid region bounds: require x1 > x0 and y1 > y0, got {(x0, y0, x1, y1)}")
    elif all(k in region for k in ("x", "y", "w", "h")):
        x, y, w, h = (_parse_num(region[k], k) for k in ("x", "y", "w", "h"))
        if w <= 0.0 or h <= 0.0:
            raise ValueError(f"invalid region size: require w > 0 and h > 0, got {(w, h)}")
        x0, y0, x1, y1 = x, y, x + w, y + h
    else:
        raise ValueError("region must provide either x0,y0,x1,y1 or x,y,w,h")
    if units == "norm":
        if min(x0, y0) < 0.0 or max(x1, y1) > 1.0:
            raise ValueError(f"normalized region {(x0, y0, x1, y1)} must lie within [0, 1]")
        x0, y0, x1, y1 = x0 * img_w, y0 * img_h, x1 * img_w, y1 * img_h
    else:
        x0, y0, x1, y1 = (x0 - box_crop_x) * box_scale, (y0 - box_crop_y) * box_scale, (x1 - box_crop_x) * box_scale, (y1 - box_crop_y) * box_scale
    if x1 <= 0.0 or x0 >= img_w or y1 <= 0.0 or y0 >= img_h:
        raise ValueError(f"region {(x0, y0, x1, y1)} lies outside image bounds {img_w}x{img_h}")
    if strict_min and (x0 < 0.0 or y0 < 0.0 or x1 > img_w or y1 > img_h):
        raise ValueError(f"strict-min requires full region {(x0, y0, x1, y1)} within capture bounds {img_w}x{img_h}")
    ix0, iy0 = max(0, min(img_w - 1, math.floor(x0))), max(0, min(img_h - 1, math.floor(y0)))
    return ix0, iy0, max(ix0 + 1, min(img_w, math.ceil(x1))), max(iy0 + 1, min(img_h, math.ceil(y1)))


def _blend(fg: tuple[int, int, int], bg: tuple[int, int, int], a: float) -> tuple[int, int, int]:
    return round(a * fg[0] + (1.0 - a) * bg[0]), round(a * fg[1] + (1.0 - a) * bg[1]), round(a * fg[2] + (1.0 - a) * bg[2])


class _RunningStats:
    """Fixed-memory Welford luminance accumulator plus 0.001-step WCAG ratio histogram."""

    def __init__(self, req: float = 0.0) -> None:
        self.n = 0
        self.below_req = 0
        self.req = req
        self.mean = 0.0
        self.m2 = 0.0
        self.min_ratio = math.inf
        self.min_xy = [0, 0]
        self.hist = array("I", [0]) * HIST_BINS

    def add(self, ratio: float, bg_luma: float, x: int, y: int) -> None:
        self.n += 1
        self.below_req += (ratio < self.req)
        delta = bg_luma - self.mean
        self.mean += delta / self.n
        self.m2 += delta * (bg_luma - self.mean)
        if ratio < self.min_ratio:
            self.min_ratio = ratio
            self.min_xy = [x, y]
        b = round((ratio - 1.0) * 1000.0)
        self.hist[0 if b < 0 else (HIST_BINS - 1 if b >= HIST_BINS else b)] += 1

    def _at_rank(self, rank: int) -> float:
        seen = 0
        for b, cnt in enumerate(self.hist):
            if cnt:
                if seen + cnt > rank:
                    return 1.0 + b / 1000.0
                seen += cnt
        return 1.0

    def percentile(self, q: float) -> float:
        if self.n == 0:
            return 0.0
        if self.n == 1:
            return self.min_ratio
        idx = (q / 100.0) * (self.n - 1)
        lo, hi = math.floor(idx), math.ceil(idx)
        v_lo = self._at_rank(lo)
        return v_lo if lo == hi else v_lo + (idx - lo) * (self._at_rank(hi) - v_lo)

    def std(self) -> float:
        return 0.0 if self.n <= 1 else math.sqrt(self.m2 / self.n)


def _sample_patch(
    rgba: bytearray, img_w: int, x0: int, y0: int, x1: int, y1: int,
    fg_rgb: tuple[int, int, int], fg_alpha: float, fg_luma: float,
    backdrop: tuple[int, int, int] | None, screen_composite: bool, req: float = 0.0,
) -> tuple[float, float, float, float, float, list[int], int, int, float, bool]:
    translucent = fg_alpha < 0.999
    all_st, bg_st = _RunningStats(req), (_RunningStats(req) if screen_composite else None)
    matched = total = 0
    for y in range(y0, y1):
        row = y * img_w * 4
        for x in range(x0, x1):
            i = row + x * 4
            a = rgba[i + 3]
            rgb = (rgba[i], rgba[i + 1], rgba[i + 2])
            if a < 255:
                if backdrop is None:
                    raise ValueError("non-opaque PNG requires --backdrop <opaque-color> for contrast measurement")
                rgb = _blend(rgb, backdrop, a / 255.0)
            bg_l = _rgb_luma(*rgb)
            eff = _rgb_luma(*_blend(fg_rgb, rgb, fg_alpha)) if translucent else fg_luma
            ratio = _wcag_ratio(eff, bg_l)
            all_st.add(ratio, bg_l, x, y)
            total += 1
            if bg_st is not None:
                exp = _blend(fg_rgb, rgb, fg_alpha) if translucent else fg_rgb
                if max(abs(rgb[0] - exp[0]), abs(rgb[1] - exp[1]), abs(rgb[2] - exp[2])) <= FG_MATCH_TOL:
                    matched += 1
                else:
                    bg_st.add(ratio, bg_l, x, y)
    fg_share = (matched / total) if (screen_composite and total > 0) else 0.0
    ambiguous = bool(screen_composite and (fg_share > MAX_COMPOSITE_INK_SHARE or bg_st is None or bg_st.n == 0))
    st = all_st if (bg_st is None or ambiguous) else bg_st
    return (
        st.percentile(50), st.percentile(15), st.percentile(20),
        st.std(), st.min_ratio, st.min_xy, st.below_req, st.n, fg_share, ambiguous,
    )


def _parse_font_weight(raw: object) -> float:
    if isinstance(raw, bool):
        raise ValueError(f"invalid fontWeight: {raw!r}")
    if isinstance(raw, (int, float)):
        return _parse_num(raw, "fontWeight", 1.0, 1000.0)
    text = str(raw).strip().lower()
    if text in NAMED_WEIGHTS:
        return NAMED_WEIGHTS[text]
    if text in ("bolder", "lighter"):
        raise ValueError(f"relative fontWeight {raw!r} must be resolved to a numeric computed weight")
    return _parse_num(text, "fontWeight", 1.0, 1000.0)


def _parse_optional_bool(region: dict, *keys: str) -> bool:
    seen = []
    for key in keys:
        if region.get(key) is not None:
            if not isinstance(region[key], bool):
                raise ValueError(f"{key} must be a JSON boolean, got {region[key]!r}")
            seen.append(region[key])
    if len(set(seen)) > 1:
        raise ValueError(f"conflicting boolean values across {keys}")
    return seen[0] if seen else False


def check_pixel_contrast(
    image_path: Path, regions: list[dict], *, min_ratio_override: float | None = None,
    worst_factor: float = 0.85, max_luma_std: float = 0.20, allow_busy_bg: bool = False,
    backdrop_color: str | None = None, screen_composite: bool = False,
    strict_min: bool = False, default_units: str = "px", scale: float = 1.0,
    crop_x: float = 0.0, crop_y: float = 0.0,
) -> dict:
    """Audit rendered WCAG contrast metrics, floor min_ratio, subcell screening, and bg std dev."""
    if min_ratio_override is not None:
        min_ratio_override = _parse_num(min_ratio_override, "--min-ratio", 0.0, math.inf, gt=True)
    worst_factor = _parse_num(worst_factor, "--worst-factor", 0.0, 1.0, gt=True)
    max_luma_std = _parse_num(max_luma_std, "--max-luma-std", 0.0, 1.0)
    scale = _parse_num(scale, "--scale", 0.0, math.inf, gt=True)
    crop_x, crop_y = _parse_num(crop_x, "--crop-x"), _parse_num(crop_y, "--crop-y")
    backdrop: tuple[int, int, int] | None = None
    if backdrop_color is not None:
        br, bg, bb, ba = parse_css_color(backdrop_color)
        if ba < 0.999:
            raise ValueError(f"--backdrop must be opaque, got {backdrop_color!r}")
        backdrop = (br, bg, bb)
    if not regions:
        raise ValueError("at least one region must be supplied")
    img_w, img_h, _, rgba = decode_png(image_path)
    results, all_passed = [], True
    for region in regions:
        label = str(region.get("label") or "text")
        fr, fg, fb, fg_alpha = parse_css_color(region.get("color"))
        raw_size = region.get("fontSize")
        if raw_size is None or str(raw_size).strip() == "":
            font_size = 16.0
        else:
            sz = str(raw_size).strip().removesuffix("px") if isinstance(raw_size, str) else raw_size
            font_size = _parse_num(sz, "fontSize", 0.0, math.inf, gt=True)
        font_weight = _parse_font_weight(region.get("fontWeight", 400))
        is_large = font_size >= LARGE_NORMAL_PX or (font_size >= LARGE_BOLD_PX and font_weight >= 700.0)
        req = (
            min_ratio_override if min_ratio_override is not None
            else (_parse_num(region["minRatio"], f"{label}.minRatio", 0.0, math.inf, gt=True)
                  if region.get("minRatio") is not None else (3.0 if is_large else 4.5))
        )
        req_worst = req * worst_factor
        x0, y0, x1, y1 = _resolve_box_pixels(
            region, img_w, img_h, default_units=default_units, scale=scale, crop_x=crop_x, crop_y=crop_y, strict_min=strict_min,
        )
        fg_luma = _rgb_luma(fr, fg, fb)
        med, p15, _, bg_std, min_r, min_xy, below_px, samp_n, fg_share, ambig = _sample_patch(
            rgba, img_w, x0, y0, x1, y1, (fr, fg, fb), fg_alpha, fg_luma, backdrop, screen_composite, req,
        )
        bw, bh = x1 - x0, y1 - y0
        last_med, _, last_p20, _, _, _, _, _, bot_share, bot_ambig = _sample_patch(
            rgba, img_w, x0, max(y0, min(y1 - 1, y0 + round(bh * 0.7))), x1, y1, (fr, fg, fb), fg_alpha, fg_luma, backdrop, screen_composite, req,
        )
        ambiguous_patches: list[dict] = []
        max_share, max_patch = fg_share, "main"
        if ambig:
            ambiguous_patches.append({"patch": "main", "fg_match_share": round(fg_share, 4)})
        if bot_share > max_share:
            max_share, max_patch = bot_share, "bottom_30pct"
        if bot_ambig:
            ambiguous_patches.append({"patch": "bottom_30pct", "fg_match_share": round(bot_share, 4)})
        worst_cell = med
        if bw >= 30 and bh >= 16:
            cols = 3 if bw >= 90 else 2
            for r in range(2):
                cy0, cy1 = y0 + round((bh * r) / 2.0), y0 + round((bh * (r + 1)) / 2.0)
                for c in range(cols):
                    cx0, cx1 = x0 + round((bw * c) / cols), x0 + round((bw * (c + 1)) / cols)
                    if cx1 > cx0 and cy1 > cy0:
                        c_med, _, _, _, _, _, _, _, c_share, c_ambig = _sample_patch(
                            rgba, img_w, cx0, cy0, cx1, cy1, (fr, fg, fb), fg_alpha, fg_luma, backdrop, screen_composite, req,
                        )
                        worst_cell = min(worst_cell, c_med)
                        pname = f"subcell_r{r}_c{c}"
                        if c_share > max_share:
                            max_share, max_patch = c_share, pname
                        if c_ambig:
                            ambiguous_patches.append({"patch": pname, "fg_match_share": round(c_share, 4)})
        skip_busy = bool(allow_busy_bg or _parse_optional_bool(region, "allowBusyBg", "allow_busy_bg"))
        reasons = [msg for cond, msg in (
            (med < req, f"median {med:.2f}:1 < {req:.2f}:1"),
            (p15 < req_worst, f"p15 {p15:.2f}:1 < {req_worst:.2f}:1"),
            (worst_cell < req_worst, f"subcell-median {worst_cell:.2f}:1 < {req_worst:.2f}:1"),
            (last_p20 < req_worst, f"bottom-30%-p20 {last_p20:.2f}:1 < {req_worst:.2f}:1"),
            (not skip_busy and bg_std > max_luma_std, f"busy-background std-dev {bg_std:.2f} > {max_luma_std:.2f}"),
            (strict_min and min_r < req, f"min_ratio {min_r:.2f}:1 at {min_xy} < {req:.2f}:1 ({below_px} px below threshold)"),
            (bool(ambiguous_patches), f"composite screening ambiguous at {ambiguous_patches[0]['patch'] if ambiguous_patches else ''} ({max_share:.2f} > {MAX_COMPOSITE_INK_SHARE:.2f}); verify on text-hidden capture"),
        ) if cond]
        all_passed = all_passed and not reasons
        entry: dict = {
            "label": label, "passed": not reasons, "box_px": [x0, y0, x1, y1],
            "font_size": font_size, "font_weight": font_weight, "required_ratio": req,
            "min_ratio": round(min_r, 3), "min_ratio_xy": min_xy, "min_ratio_below_required": min_r < req,
            "below_required_px": below_px, "below_required_pct": round(100.0 * below_px / max(1, samp_n), 2),
            "median_ratio": round(med, 3), "p15_ratio": round(p15, 3),
            "worst_cell_median": round(worst_cell, 3), "last_line_median": round(last_med, 3),
            "last_line_p20": round(last_p20, 3), "bg_std": round(bg_std, 4), "reasons": reasons,
        }
        if min_r < req and not strict_min:
            entry["min_ratio_warning"] = (
                f"{below_px} pixels ({round(100.0 * below_px / max(1, samp_n), 2)}%) fall below {req:.2f}:1 "
                f"(lowest {min_r:.3f}:1 at diagnostic point {min_xy}); sign-off requires --strict-min pass or checking every below-threshold pixel against glyphs"
            )
        if screen_composite:
            entry["fg_match_share"] = round(fg_share, 4)
            entry["max_fg_match_share"] = round(max_share, 4)
            entry["max_fg_match_patch"] = max_patch
            if ambiguous_patches:
                entry["ambiguous_patches"] = ambiguous_patches
            if max_share > WARN_COMPOSITE_INK_SHARE:
                entry["uncertainty"] = f"composite screening cannot isolate glyphs from matching background ({max_patch}: {max_share:.2f}); confirm on a text-hidden capture"
        results.append(entry)
    scope = (
        "pixel-floor WCAG audit over supplied background capture"
        if (strict_min and not screen_composite)
        else ("composite screening only; pass --strict-min or verify all below_required_px areas on a text-hidden capture before sign-off"
              if screen_composite
              else "box-region percentile screening only (min_ratio_xy is diagnostic); sign-off requires --strict-min pass or checking all below_required_px areas against glyphs")
    )
    return {
        "status": "PASS" if all_passed else "FAIL",
        "mode": "composite_screen" if screen_composite else ("exact_floor" if strict_min else "background_screen"),
        "verification_scope": scope, "image": str(image_path.resolve()), "dimensions": [img_w, img_h], "results": results,
    }


def _no_duplicate_keys(pairs: list[tuple[str, object]]) -> dict[str, object]:
    obj: dict[str, object] = {}
    for key, val in pairs:
        if key in obj:
            raise ValueError(f"duplicate JSON key: {key!r}")
        obj[key] = val
    return obj


def _parse_region_spec(spec: str) -> dict:
    parts = [p.strip() for p in spec.split("|")]
    if len(parts) < 3 or not parts[0] or not parts[1]:
        raise ValueError("region spec must be 'label|color|x0,y0,x1,y1[|fontSize[|fontWeight]]'")
    raw_coords = [c.strip() for c in parts[2].split(",")]
    if len(raw_coords) != 4:
        raise ValueError(f"expected 4 coordinates in {parts[2]!r}")
    x0, y0, x1, y1 = (_parse_num(c, "region coordinate") for c in raw_coords)
    item: dict = {"label": parts[0], "color": parts[1], "x0": x0, "y0": y0, "x1": x1, "y1": y1}
    if len(parts) >= 4 and parts[3]:
        item["fontSize"] = parts[3]
    if len(parts) >= 5 and parts[4]:
        item["fontWeight"] = parts[4]
    return item


def _load_regions(boxes_paths: list[Path], region_specs: list[str]) -> list[dict]:
    regions: list[dict] = []
    for box_path in boxes_paths:
        payload = json.loads(read_regular_bytes(box_path, MAX_JSON_BYTES).decode("utf-8"), object_pairs_hook=_no_duplicate_keys)
        entries = payload.get("boxes") if isinstance(payload, dict) else payload
        if not isinstance(entries, list):
            raise ValueError(f"unsupported boxes JSON structure in {box_path}")
        for idx, entry in enumerate(entries):
            if not isinstance(entry, dict):
                raise ValueError(f"{box_path}: boxes[{idx}] must be an object")
            regions.append(entry)
    return regions + [_parse_region_spec(spec) for spec in region_specs]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p_con = sub.add_parser("contrast", help="audit rendered WCAG contrast metrics over PNG captures")
    p_con.add_argument("image", type=Path, help="input sRGB PNG capture path")
    p_con.add_argument("--boxes", type=Path, action="append", default=[], help="JSON file of measured text boxes")
    p_con.add_argument("--region", action="append", default=[], help="'label|color|x0,y0,x1,y1[|fontSize[|fontWeight]]'")
    p_con.add_argument("--units", choices=("px", "norm"), default="px", help="default box coordinate units (default px)")
    p_con.add_argument("--scale", type=float, default=1.0, help="capture pixel scale per input unit when units=px (default 1.0)")
    p_con.add_argument("--crop-x", type=float, default=0.0, help="crop x offset before scaling when units=px")
    p_con.add_argument("--crop-y", type=float, default=0.0, help="crop y offset before scaling when units=px")
    p_con.add_argument("--backdrop", type=str, default=None, help="opaque CSS color behind non-opaque PNGs")
    p_con.add_argument("--screen-composite", action="store_true", help="screen composite screenshots with glyphs present")
    p_con.add_argument("--strict-min", action="store_true", help="fail if any sampled pixel min_ratio falls below required ratio")
    p_con.add_argument("--min-ratio", type=float, default=None, help="override required contrast ratio")
    p_con.add_argument("--max-luma-std", type=float, default=0.20, help="max background luminance std dev (default 0.20)")
    p_con.add_argument("--worst-factor", type=float, default=0.85, help="p15/subcell/bottom-30 percent floor factor (default 0.85)")
    p_con.add_argument("--allow-busy-bg", action="store_true", help="skip bg_std busy-background failure check")

    p_alp = sub.add_parser("alpha", help="inspect RGBA PNG edge contact and 100 percent opaque wipe bands")
    p_alp.add_argument("image", type=Path, help="input RGBA PNG layer path")
    for sub_p in (p_con, p_alp):
        sub_p.add_argument("--out", type=Path, default=None, help="optional output JSON path")
        sub_p.add_argument("--force", action="store_true", help="atomically replace an existing regular --out file")

    args = parser.parse_args(argv)
    try:
        report = inspect_alpha_bounds(args.image) if args.cmd == "alpha" else check_pixel_contrast(
            args.image, _load_regions(args.boxes, args.region), min_ratio_override=args.min_ratio,
            worst_factor=args.worst_factor, max_luma_std=args.max_luma_std, allow_busy_bg=args.allow_busy_bg,
            backdrop_color=args.backdrop, screen_composite=args.screen_composite, strict_min=args.strict_min,
            default_units=args.units, scale=args.scale, crop_x=args.crop_x, crop_y=args.crop_y,
        )
        text = json.dumps(report, indent=2)
        if args.out is not None:
            write_text_safe(args.out, text + "\n", force=args.force)
        print(text)
        return 0 if report["status"] == "PASS" else 1
    except FileExistsError as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1
    except (OSError, ValueError, json.JSONDecodeError, zlib.error) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
