#!/usr/bin/env python3
"""Check a chart palette against a surface: WCAG contrast and pairwise distinctness.

Each color must reach the minimum contrast against the background (WCAG 2.2 SC 1.4.11 asks
3:1 for marks needed to read a chart). Each pair must differ by at least the minimum
CIEDE2000 distance under normal vision and simulated protanopia, deuteranopia, and
tritanopia (Machado, Oliveira and Fernandes 2009 matrices at full severity, applied in
linear RGB). Exit 0 when every check passes, 1 when any fails, 2 on bad input.
"""

import argparse
import json
import math
import re
import sys

HEX = re.compile(r"^#?([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$")

CVD = {
    "protanopia": ((0.152286, 1.052583, -0.204868),
                   (0.114503, 0.786281, 0.099216),
                   (-0.003882, -0.048116, 1.051998)),
    "deuteranopia": ((0.367322, 0.860646, -0.227968),
                     (0.280085, 0.672501, 0.047413),
                     (-0.011820, 0.042940, 0.968881)),
    "tritanopia": ((1.255528, -0.076749, -0.178779),
                   (-0.078411, 0.930809, 0.147602),
                   (0.004733, 0.691367, 0.303900)),
}


def parse_hex(value: str) -> tuple[float, float, float]:
    match = HEX.match(value.strip())
    if not match:
        raise ValueError(f"not a hex color: {value!r}")
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    return tuple(int(digits[i:i + 2], 16) / 255 for i in (0, 2, 4))


def to_linear(c: float) -> float:
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb) -> float:
    r, g, b = (to_linear(c) for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b) -> float:
    la, lb = luminance(a), luminance(b)
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def lin_to_lab(lin) -> tuple[float, float, float]:
    r, g, b = lin
    x = (0.4124564 * r + 0.3575761 * g + 0.1804375 * b) / 0.95047
    y = 0.2126729 * r + 0.7151522 * g + 0.0721750 * b
    z = (0.0193339 * r + 0.1191920 * g + 0.9503041 * b) / 1.08883

    def f(t: float) -> float:
        return t ** (1 / 3) if t > 216 / 24389 else (24389 / 27 * t + 16) / 116

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def simulate(rgb, kind: str | None):
    lin = [to_linear(c) for c in rgb]
    if kind:
        m = CVD[kind]
        lin = [min(1.0, max(0.0, sum(m[i][j] * lin[j] for j in range(3)))) for i in range(3)]
    return lin_to_lab(lin)


def ciede2000(lab1, lab2) -> float:
    l1, a1, b1 = lab1
    l2, a2, b2 = lab2
    c1, c2 = math.hypot(a1, b1), math.hypot(a2, b2)
    cbar = (c1 + c2) / 2
    g = 0.5 * (1 - math.sqrt(cbar ** 7 / (cbar ** 7 + 25 ** 7)))
    a1p, a2p = (1 + g) * a1, (1 + g) * a2
    c1p, c2p = math.hypot(a1p, b1), math.hypot(a2p, b2)
    h1p = math.degrees(math.atan2(b1, a1p)) % 360 if c1p else 0.0
    h2p = math.degrees(math.atan2(b2, a2p)) % 360 if c2p else 0.0
    dl = l2 - l1
    dc = c2p - c1p
    if c1p * c2p == 0:
        dh = 0.0
    elif abs(h2p - h1p) <= 180:
        dh = h2p - h1p
    elif h2p - h1p > 180:
        dh = h2p - h1p - 360
    else:
        dh = h2p - h1p + 360
    dhh = 2 * math.sqrt(c1p * c2p) * math.sin(math.radians(dh / 2))
    lbar = (l1 + l2) / 2
    cbarp = (c1p + c2p) / 2
    if c1p * c2p == 0:
        hbarp = h1p + h2p
    elif abs(h1p - h2p) <= 180:
        hbarp = (h1p + h2p) / 2
    elif h1p + h2p < 360:
        hbarp = (h1p + h2p + 360) / 2
    else:
        hbarp = (h1p + h2p - 360) / 2
    t = (1 - 0.17 * math.cos(math.radians(hbarp - 30)) + 0.24 * math.cos(math.radians(2 * hbarp))
         + 0.32 * math.cos(math.radians(3 * hbarp + 6)) - 0.20 * math.cos(math.radians(4 * hbarp - 63)))
    dtheta = 30 * math.exp(-(((hbarp - 275) / 25) ** 2))
    rc = 2 * math.sqrt(cbarp ** 7 / (cbarp ** 7 + 25 ** 7))
    sl = 1 + 0.015 * (lbar - 50) ** 2 / math.sqrt(20 + (lbar - 50) ** 2)
    sc = 1 + 0.045 * cbarp
    sh = 1 + 0.015 * cbarp * t
    rt = -math.sin(math.radians(2 * dtheta)) * rc
    return math.sqrt((dl / sl) ** 2 + (dc / sc) ** 2 + (dhh / sh) ** 2 + rt * (dc / sc) * (dhh / sh))


def check(bg: str, colors: list[str], min_contrast: float, min_delta: float) -> dict:
    bg_rgb = parse_hex(bg)
    rgbs = [parse_hex(c) for c in colors]
    contrast_rows = []
    for name, rgb in zip(colors, rgbs):
        ratio = contrast(rgb, bg_rgb)
        contrast_rows.append({"color": name, "contrast": round(ratio, 2), "pass": ratio >= min_contrast})
    pair_rows = []
    for vision in (None, *CVD):
        labs = [simulate(rgb, vision) for rgb in rgbs]
        for i in range(len(colors)):
            for j in range(i + 1, len(colors)):
                delta = ciede2000(labs[i], labs[j])
                pair_rows.append({
                    "vision": vision or "normal",
                    "pair": [colors[i], colors[j]],
                    "delta_e": round(delta, 1),
                    "pass": delta >= min_delta,
                })
    warnings = []
    if len(colors) > 8:
        warnings.append(f"{len(colors)} colors: more than eight categories rarely stay distinct; group or highlight instead")
    ok = all(r["pass"] for r in contrast_rows) and all(r["pass"] for r in pair_rows)
    return {"background": bg, "min_contrast": min_contrast, "min_delta_e": min_delta,
            "contrast": contrast_rows, "pairs": pair_rows, "warnings": warnings, "pass": ok}


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--bg", required=True, help="surface color the marks sit on, as hex")
    parser.add_argument("--min-contrast", type=float, default=3.0)
    parser.add_argument("--min-delta", type=float, default=8.0)
    parser.add_argument("--json", action="store_true")
    parser.add_argument("colors", nargs="+", help="series colors as hex, in categorical order")
    try:
        args = parser.parse_args(argv)
    except SystemExit as exc:
        return 2 if exc.code else 0
    try:
        result = check(args.bg, args.colors, args.min_contrast, args.min_delta)
    except ValueError as exc:
        print(f"palette_check: {exc}", file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Background {args.bg}: contrast minimum {args.min_contrast}:1, CIEDE2000 minimum {args.min_delta}")
        for row in result["contrast"]:
            print(f"  {'ok  ' if row['pass'] else 'FAIL'} {row['color']} contrast {row['contrast']}:1")
        failing = [r for r in result["pairs"] if not r["pass"]]
        print(f"  pairs checked: {len(result['pairs'])} across normal and three simulated visions; failing: {len(failing)}")
        for row in failing:
            print(f"  FAIL {row['vision']}: {row['pair'][0]} vs {row['pair'][1]} delta E {row['delta_e']}")
        for warning in result["warnings"]:
            print(f"  note: {warning}")
        print("PASS" if result["pass"] else "FAIL")
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
