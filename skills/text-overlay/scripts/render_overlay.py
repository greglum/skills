#!/usr/bin/env python3
"""Render a typography or HTML/CSS overlay payload to a transparent PNG with embedded payload metadata.

Uses strict Mustache variable substitution, safe headless Chromium capture
(never launching Google Chrome.app), and PNG tEXt metadata embedding.
"""

from __future__ import annotations

import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from urllib.parse import quote_plus, urlparse

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).resolve().parent))

from png_meta import PAYLOAD_TEXT_CHUNK_KEYWORD, embed_payload, extract_payload
from template_strict import MissingVariableError, render_strict, variables_to_dict

BROWSER_ENV = "TEXT_OVERLAY_BROWSER"
MIN_SHRINK_SIZE = 4
VIRTUAL_TIME_BUDGET_MS = 10000
DEFAULT_STYLE = "html, body { margin:0; padding:0; background: transparent; }"

_HEX_COLOR_RE = re.compile(r"^#[0-9A-Fa-f]{6}\Z")
_FONT_FAMILY_RE = re.compile(r"^[A-Za-z0-9 +\-']{1,64}\Z")
_FONT_WEIGHTS = (100, 200, 300, 400, 500, 600, 700, 800, 900)
_QUIET_HOSTS = ("fonts.googleapis.com", "fonts.gstatic.com")


def _is_disallowed_chrome(path_or_cmd: str) -> bool:
    norm = path_or_cmd.replace("\\", "/").lower()
    if "google chrome for testing" in norm:
        return False
    base = Path(norm).name
    return "google chrome.app" in norm or base in ("google-chrome", "google-chrome-stable", "google chrome", "chrome")


def _discover_playwright_browsers() -> list[str]:
    roots = [Path.home() / "Library" / "Caches" / "ms-playwright", Path.home() / ".cache" / "ms-playwright"]
    patterns = (
        "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell",
        "chromium_headless_shell-*/chrome-headless-shell-*/chrome-headless-shell.exe",
        "chromium-*/chrome-mac*/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing",
        "chromium-*/chrome-linux*/chrome",
    )
    found: list[str] = []
    for root in roots:
        if not root.is_dir():
            continue
        for pat in patterns:
            found.extend(str(p) for p in sorted(root.glob(pat), reverse=True) if p.is_file())
    return found


def find_browser(explicit: str | None = None) -> str | None:
    """Resolve a safe headless Chromium binary, rejecting Google Chrome.app (Chromium issue 577651758)."""
    for env_val in (explicit, os.environ.get(BROWSER_ENV), os.environ.get("CHROME_PATH")):
        if not env_val:
            continue
        if _is_disallowed_chrome(env_val):
            raise ValueError(f"refusing Google Chrome {env_val!r} (issue 577651758); use chrome-headless-shell or Chromium")
        resolved = shutil.which(env_val) or (env_val if Path(env_val).is_file() else None)
        if not resolved:
            raise ValueError(f"browser executable not found: {env_val!r}")
        if _is_disallowed_chrome(resolved):
            raise ValueError(f"refusing Google Chrome path {resolved!r}")
        return resolved

    for candidate in (
        *_discover_playwright_browsers(),
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "chrome-headless-shell",
        "chromium",
        "chromium-browser",
    ):
        resolved = shutil.which(candidate) or (candidate if Path(candidate).is_file() else None)
        if resolved and not _is_disallowed_chrome(resolved):
            return resolved
    return None


def _check_int(value, field: str, low: int, high: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or not low <= value <= high:
        raise ValueError(f"{field} must be int in [{low}, {high}]")
    return value


def _check_num(value, field: str, low: float, high: float) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not low <= value <= high:
        raise ValueError(f"{field} must be number in [{low}, {high}]")
    return float(value)


def _check_text(value: str, field: str) -> str:
    try:
        value.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"{field} contains invalid UTF-16 surrogate") from exc
    return value


def _check_choice(value, field: str, choices: tuple):
    if value not in choices:
        raise ValueError(f"{field} must be one of {list(choices)}")
    return value


def _check_value(value, field: str):
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return _check_text(value, field)
    if isinstance(value, list):
        for idx, item in enumerate(value):
            _check_value(item, f"{field}[{idx}]")
        return value
    if not isinstance(value, dict):
        raise ValueError(f"{field} must be string, bool, list, or object")
    for key, item in value.items():
        if not isinstance(key, str) or not key:
            raise ValueError(f"{field} requires non-empty string keys")
        _check_text(key, f"{field} key")
        _check_value(item, f"{field}.{key}")
    return value


def validate_payload(payload: dict) -> tuple[str, dict]:
    """Validate an overlay JSON payload and return (kind, normalized_data)."""
    if not isinstance(payload, dict):
        raise ValueError("payload must be a JSON object")
    has_text, has_rich = "text_template" in payload, "html_template" in payload
    if has_text == has_rich:
        raise ValueError("provide exactly one of text_template or html_template")

    data = dict(payload)
    variables = data.get("variables", [])
    if not isinstance(variables, list):
        raise ValueError("variables must be a list")
    for entry in variables:
        if not isinstance(entry, dict) or not entry.get("key") or not isinstance(entry["key"], str) or "value" not in entry:
            raise ValueError("variable requires string key and value")
        _check_text(entry["key"], "variable key")
        _check_value(entry["value"], entry["key"])
    data["variables"] = variables
    _check_int(data.get("canvas_width"), "canvas_width", 1, 8192)
    _check_int(data.get("canvas_height"), "canvas_height", 1, 8192)

    if has_rich:
        if not isinstance(data["html_template"], str) or not data["html_template"]:
            raise ValueError("html_template required")
        _check_text(data["html_template"], "html_template")
        if data.get("css") is not None:
            if not isinstance(data["css"], str):
                raise ValueError("css must be a string")
            _check_text(data["css"], "css")
        else:
            data["css"] = None
        data["device_scale_factor"] = _check_num(data.get("device_scale_factor", 1.0), "device_scale_factor", 0.5, 4.0)
        prefixes = data.get("allowed_url_prefixes", [])
        if not isinstance(prefixes, list) or not all(isinstance(p, str) and p.startswith("https://") and "@" not in p and ".." not in p for p in prefixes):
            raise ValueError("invalid allowed_url_prefixes")
        data["allowed_url_prefixes"] = prefixes
        return "rich", data

    if not isinstance(data["text_template"], str) or not data["text_template"]:
        raise ValueError("text_template required")
    _check_text(data["text_template"], "text_template")
    family, url = data.get("font_family"), data.get("font_url")
    if (family is None) == (url is None):
        raise ValueError("provide one of font_family or font_url")
    if family is not None and (not isinstance(family, str) or not _FONT_FAMILY_RE.match(family)):
        raise ValueError("invalid font_family")
    if url is not None and (not isinstance(url, str) or not (url.startswith("https://") or url.startswith("data:"))):
        raise ValueError("font_url must be https:// or data:")
    data["font_family"], data["font_url"] = family, url
    data["font_weight"] = _check_choice(data.get("font_weight", 400), "font_weight", _FONT_WEIGHTS)
    data["font_style"] = _check_choice(data.get("font_style", "normal"), "font_style", ("normal", "italic"))
    data["size"] = _check_int(data.get("size"), "size", 4, 2048)
    color = data.get("color", "#000000")
    if not isinstance(color, str) or not _HEX_COLOR_RE.match(color):
        raise ValueError("color must be #RRGGBB")
    data["color"] = color
    data["align"] = _check_choice(data.get("align", "left"), "align", ("left", "center", "right"))
    bbox = data.get("bbox")
    if not isinstance(bbox, list) or len(bbox) != 1 or not isinstance(bbox[0], dict):
        raise ValueError("bbox must hold one {x,y,w,h}")
    b = bbox[0]
    x, y = _check_int(b.get("x"), "bbox.x", 0, 8192), _check_int(b.get("y"), "bbox.y", 0, 8192)
    w, h = _check_int(b.get("w"), "bbox.w", 1, 8192), _check_int(b.get("h"), "bbox.h", 1, 8192)
    if x + w > data["canvas_width"] or y + h > data["canvas_height"]:
        raise ValueError("bbox exceeds canvas bounds")
    data["bbox"] = [{"x": x, "y": y, "w": w, "h": h}]
    data["line_height"] = _check_num(data.get("line_height", 1.2), "line_height", 0.5, 4.0)
    data["letter_spacing"] = _check_num(data.get("letter_spacing", 0.0), "letter_spacing", -1000.0, 1000.0)
    data["overflow"] = _check_choice(data.get("overflow", "wrap"), "overflow", ("clip", "wrap", "shrink"))
    data["system_font"] = bool(data.get("system_font", False))
    return "text", data


def assemble_html(body: str, css: str | None = None) -> str:
    extra = f"\n{css}" if css else ""
    return f'<!doctype html><html><head><meta charset="utf-8"><style>{DEFAULT_STYLE}{extra}</style></head><body>{body}</body></html>'


def text_layer_html(
    data: dict,
    rendered_text: str,
    font_size: int,
    measure: bool = False,
    allow_remote_fonts: bool = True,
) -> str:
    box = data["bbox"][0]
    if data.get("font_family"):
        family = data["font_family"]
        ital = 1 if data["font_style"] == "italic" else 0
        url = f"https://fonts.googleapis.com/css2?family={quote_plus(family)}:ital,wght@{ital},{data['font_weight']}&display=block"
        head = "" if (data.get("system_font") or not allow_remote_fonts) else f'<link rel="stylesheet" href="{url}">'
        css = None
    else:
        family, head = "overlay-custom-font", ""
        css = (
            f"@font-face {{ font-family: '{family}'; src: url('{data['font_url']}'); "
            f"font-weight: {data['font_weight']}; font-style: {data['font_style']}; font-display: block; }}"
        )
    clip = f" height:{box['h']}px; overflow:hidden;" if data["overflow"] == "clip" else ""
    body = (
        f'{head}<div style="position:relative; width:{data["canvas_width"]}px; height:{data["canvas_height"]}px; overflow:hidden;">'
        f'<div style="position:absolute; left:{box["x"]}px; top:{box["y"]}px; width:{box["w"]}px;{clip}">'
        f'<div id="overlay-text" style="font-family:\'{family}\', sans-serif; font-weight:{data["font_weight"]}; '
        f"font-style:{data['font_style']}; font-size:{font_size}px; color:{data['color']}; text-align:{data['align']}; "
        f'line-height:{data["line_height"]}; letter-spacing:{data["letter_spacing"]}px; white-space:pre-wrap; overflow-wrap:break-word;">'
        f"{html.escape(rendered_text)}</div></div></div>"
    )
    if measure:
        body += (
            "<script>Promise.resolve(document.fonts && document.fonts.ready).then(function () {"
            'var el = document.getElementById("overlay-text");'
            f"var max = {box['h']}, lo = {MIN_SHRINK_SIZE}, hi = {font_size}, fit = -1;"
            'function hAt(px) { el.style.fontSize = px + "px"; return el.getBoundingClientRect().height; }'
            "if (hAt(lo) <= max) { fit = lo; while (lo < hi) { var mid = Math.floor((lo + hi + 1) / 2); "
            "if (hAt(mid) <= max) { fit = mid; lo = mid; } else { hi = mid - 1; } } }"
            'document.body.setAttribute("data-fitted-size", String(fit)); });</script>'
        )
    return assemble_html(body, css)


def _run_browser(browser: str, page_path: Path, extra_args: list[str], no_sandbox: bool = False) -> subprocess.CompletedProcess:
    cmd = [browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run"]
    if no_sandbox:
        cmd.append("--no-sandbox")
    cmd.extend([f"--virtual-time-budget={VIRTUAL_TIME_BUDGET_MS}", *extra_args, page_path.resolve().as_uri()])
    return subprocess.run(cmd, capture_output=True, text=True, timeout=120, check=False)


def fitted_size(browser: str, measure_doc: str, no_sandbox: bool = False) -> int:
    with tempfile.TemporaryDirectory(prefix="overlay_measure_") as tmp:
        page = Path(tmp) / "measure.html"
        page.write_text(measure_doc, encoding="utf-8")
        proc = _run_browser(browser, page, ["--dump-dom"], no_sandbox=no_sandbox)
    match = re.search(r'data-fitted-size="(-?\d+)"', proc.stdout)
    if proc.returncode != 0 or not match:
        raise RuntimeError(f"browser shrink failed (exit {proc.returncode}): {proc.stderr.strip()}")
    return int(match.group(1))


def screenshot_png(
    browser: str,
    html_doc: str,
    out_path: Path,
    width: int,
    height: int,
    scale_factor: float = 1.0,
    no_sandbox: bool = False,
) -> None:
    with tempfile.TemporaryDirectory(prefix="overlay_shot_") as tmp:
        page = Path(tmp) / "overlay.html"
        page.write_text(html_doc, encoding="utf-8")
        extra = [f"--window-size={width},{height}", "--default-background-color=00000000", f"--screenshot={out_path.resolve()}"]
        if scale_factor != 1.0:
            extra.insert(0, f"--force-device-scale-factor={scale_factor}")
        proc = _run_browser(browser, page, extra, no_sandbox=no_sandbox)
    if proc.returncode != 0 or not out_path.is_file():
        raise RuntimeError(f"browser screenshot failed (exit {proc.returncode}): {proc.stderr.strip()}")


def warn_remote_urls(html_doc: str, allowed_url_prefixes: tuple[str, ...] = ()) -> list[str]:
    allowed = {(urlparse(p).hostname or "").lower() for p in allowed_url_prefixes if urlparse(p).hostname}
    warned: list[str] = []
    for url in re.findall(r"""https?://[^\s"'<>)]+""", html_doc, flags=re.IGNORECASE):
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        quiet = parsed.scheme.lower() == "https" and (host in allowed or any(host == s or host.endswith("." + s) for s in _QUIET_HOSTS))
        if not quiet and url not in warned:
            warned.append(url)
            print(f"warning: external URL {url}; inline data: URI for offline reproducibility", file=sys.stderr)
    return warned


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--payload", type=Path, help="Path to overlay payload JSON")
    parser.add_argument("--out", type=Path, help="Output PNG (or .html with --html-only)")
    parser.add_argument("--browser", help="Explicit Chromium / chrome-headless-shell executable")
    parser.add_argument("--html-only", action="store_true", help="Write standalone HTML without browser capture")
    parser.add_argument("--no-google-fonts", action="store_true", help="Omit Google Fonts stylesheet link")
    parser.add_argument("--no-sandbox", action="store_true", help="Pass --no-sandbox for nested container sandboxes")
    parser.add_argument("--inspect", type=Path, help="Extract embedded JSON payload from a rendered PNG")
    parser.add_argument("--force", action="store_true", help="Overwrite existing output file")
    args = parser.parse_args(argv)

    try:
        if args.inspect:
            decoded = extract_payload(args.inspect.read_bytes())
            if decoded is None:
                print(json.dumps({"status": "FAIL", "error": "no text-overlay:payload chunk found"}))
                return 1
            print(json.dumps({"status": "PASS", "payload": decoded}, indent=2))
            return 0
        if not args.payload or not args.out:
            parser.error("--payload and --out are required unless --inspect is used")
        out_path = args.out.resolve()
        if out_path.exists() and not args.force:
            print(json.dumps({"status": "FAIL", "error": f"refusing to overwrite {out_path} (pass --force)"}))
            return 1

        raw_payload = json.loads(args.payload.read_text(encoding="utf-8"))
        kind, data = validate_payload(raw_payload)
        rendered = render_strict(data["html_template"] if kind == "rich" else data["text_template"], variables_to_dict(data["variables"]))
        allow_remote = not args.no_google_fonts

        if args.html_only:
            doc = assemble_html(rendered, data.get("css")) if kind == "rich" else text_layer_html(data, rendered, data["size"], allow_remote_fonts=allow_remote)
            out_path.parent.mkdir(parents=True, exist_ok=True)
            out_path.write_text(doc, encoding="utf-8")
            print(json.dumps({"status": "PASS", "mode": "html-only", "out": str(out_path)}, indent=2))
            return 0

        browser = find_browser(args.browser)
        if not browser:
            print(json.dumps({"status": "UNAVAILABLE", "error": "no Chromium or chrome-headless-shell binary found"}))
            return 2

        size = data.get("size", 0)
        if kind == "rich":
            doc = assemble_html(rendered, data.get("css"))
            warn_remote_urls(doc, tuple(data["allowed_url_prefixes"]))
        else:
            if data["overflow"] == "shrink":
                size = fitted_size(browser, text_layer_html(data, rendered, size, measure=True, allow_remote_fonts=allow_remote), no_sandbox=args.no_sandbox)
                if size < 0:
                    raise ValueError(f"text cannot fit in bbox even at {MIN_SHRINK_SIZE}px")
            doc = text_layer_html(data, rendered, size, allow_remote_fonts=allow_remote)

        scale = data.get("device_scale_factor", 1.0) if kind == "rich" else 1.0
        out_path.parent.mkdir(parents=True, exist_ok=True)
        screenshot_png(browser, doc, out_path, data["canvas_width"], data["canvas_height"], scale_factor=scale, no_sandbox=args.no_sandbox)
        out_path.write_bytes(embed_payload(out_path.read_bytes(), raw_payload))
        print(json.dumps({"status": "PASS", "out": str(out_path), "browser": browser, "fitted_size": size}, indent=2))
        return 0
    except (FileExistsError, MissingVariableError, ValueError) as exc:
        print(json.dumps({"status": "FAIL", "error": str(exc)}))
        return 1
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}))
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
