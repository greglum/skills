#!/usr/bin/env python3
"""Check a candidate reference card before it goes into a reference library.

Input is a JSON object or a Markdown card. A Markdown card has `rights` and `jobs` (inline or block list) in
frontmatter and a `## Moments` section with bullets such as
`- start=1.5 end=2.4 basis=measured: title lands`. A JSON card uses the keys `rights`,
`jobs`, `moments` (objects with `start`, optional `end`, `basis`, `note`), and optional
`preview` or `media`.

Rules: `rights` is one allowed value; one to three distinct allowed `jobs`; each moment has
`start >= 0`, `end >= start` when present, and `basis` of measured, estimated, or proposed;
a measured moment needs `--manifest` from motion-film `contact_sheet.py` and must fall
within one sampling step of a sampled time; no video file may be attached to a card.

Exit 0: clean. Exit 1: findings. Exit 2: unreadable input or manifest.
A pass does not show that the card is accurate, only that it is well formed.
"""

import argparse
import json
import math
from pathlib import Path
import re
import sys

RIGHTS = {"owned", "licensed", "cleared", "study-only", "study-stills", "synthetic", "link-only"}
JOBS = {
    "composition", "hierarchy", "layout", "typography", "palette", "light", "material",
    "silhouette", "timing", "motion-timing", "easing", "transition", "pacing", "interaction",
    "line-weight", "node-shape", "labeling", "diagram-grammar",
}
BASES = {"measured", "estimated", "proposed"}
VIDEO_SUFFIXES = {".mp4", ".mov", ".m4v", ".webm", ".mkv", ".avi", ".gif"}
MAX_JOBS = 3


class InputError(Exception):
    pass


def number(value):
    if isinstance(value, bool):
        return None
    if isinstance(value, str):
        try:
            value = float(value)
        except ValueError:
            return None
    if isinstance(value, (int, float)) and math.isfinite(value):
        return float(value)
    return None


def split_list(text):
    return [part.strip().strip("\"'") for part in text.strip().strip("[]").split(",") if part.strip()]


def parse_markdown(text):
    lines = text.splitlines()
    card = {"moments": []}
    body = lines
    if lines and lines[0].strip() == "---":
        end = next((i for i, line in enumerate(lines[1:], 1) if line.strip() == "---"), None)
        if end is None:
            raise InputError("frontmatter is not closed")
        key = None
        for line in lines[1:end]:
            item = re.match(r"^\s+-\s+(.*)$", line)
            if item and key == "jobs":
                card.setdefault("jobs", []).append(item[1].strip().strip("\"'"))
                continue
            if key == "moments":
                if item:
                    card["moments"].append({})
                    rest = item[1].strip()
                    if rest:
                        subname, subsep, subval = rest.partition(":")
                        if subsep:
                            card["moments"][-1][subname.strip()] = subval.strip().strip("\"'")
                    continue
                sub = re.match(r"^\s+([A-Za-z_]\w*)\s*:\s*(.*)$", line)
                if sub and card["moments"]:
                    card["moments"][-1][sub[1].strip()] = sub[2].strip().strip("\"'")
                    continue
            name, sep, value = line.partition(":")
            if sep and not line.startswith((" ", "\t")):
                key, value = name.strip(), value.strip()
                if key == "jobs":
                    card["jobs"] = split_list(value)
                elif key == "moments":
                    card["moments"] = [] if not value or value == "[]" else card["moments"]
                else:
                    card[key] = value.strip("\"'")
        body = lines[end + 1:]
    in_moments = False
    for line in body:
        heading = re.match(r"^#{1,6}\s+(.*?)\s*$", line)
        if heading:
            in_moments = heading[1].lower() == "moments"
        elif in_moments and line.lstrip().startswith("- "):
            head, _, note = line.lstrip()[2:].partition(":")
            moment = dict(re.findall(r"(\w+)=(\S+)", head))
            moment["note"] = note.strip()
            card["moments"].append(moment)
    return card


def load_card(path):
    try:
        text = path.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError) as error:
        raise InputError(f"cannot read card: {error}")
    if path.suffix.lower() == ".json":
        try:
            card = json.loads(text)
        except ValueError as error:
            raise InputError(f"card is not valid JSON: {error}")
        if not isinstance(card, dict):
            raise InputError("card JSON must be an object")
        return card
    return parse_markdown(text)


def load_manifest(path):
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise InputError(f"cannot read manifest: {error}")
    samples = data.get("samples") if isinstance(data, dict) else None
    if not isinstance(samples, list) or not samples:
        raise InputError("manifest has no samples")
    times = []
    for sample in samples:
        seconds = number(sample.get("seconds")) if isinstance(sample, dict) else None
        if seconds is None or seconds < 0:
            raise InputError("manifest sample without a finite non-negative seconds value")
        times.append(seconds)
    step = number(data.get("every_seconds"))
    return sorted(times), (step if step and step > 0 else 1.0)


def check_moments(moments, manifest):
    errors = []
    if not isinstance(moments, list):
        return ["moments must be a list"]
    for index, moment in enumerate(moments, 1):
        label = f"moment {index}"
        if not isinstance(moment, dict):
            errors.append(f"{label}: must be an object")
            continue
        start, end = number(moment.get("start")), moment.get("end")
        if start is None or start < 0:
            errors.append(f"{label}: start must be a number >= 0")
        if end not in (None, ""):
            end = number(end)
            if end is None or (start is not None and end < start):
                errors.append(f"{label}: end must be a number >= start")
        else:
            end = None
        basis = moment.get("basis")
        if not isinstance(basis, str) or basis not in BASES:
            errors.append(f"{label}: basis must be one of {sorted(BASES)}")
        elif basis == "measured":
            if manifest is None:
                errors.append(f"{label}: measured needs --manifest from contact_sheet.py")
            elif start is not None:
                times, step = manifest
                for name, value in (("start", start), ("end", end)):
                    if value is not None and min(abs(value - t) for t in times) > step:
                        errors.append(
                            f"{label}: measured {name} {value:g}s is not within {step:g}s of any "
                            f"manifest sample ({times[0]:g}s to {times[-1]:g}s)"
                        )
    return errors


def check_card(card, manifest=None):
    errors = []
    rights = card.get("rights")
    if not isinstance(rights, str) or not rights.strip():
        errors.append("rights is missing; clear rights before anything else")
    elif rights not in RIGHTS:
        errors.append(f"rights {rights!r} is not one of {sorted(RIGHTS)}")
    jobs = card.get("jobs")
    if not isinstance(jobs, list) or not 1 <= len(jobs) <= MAX_JOBS:
        errors.append(f"jobs must list 1 to {MAX_JOBS} entries")
    else:
        unknown = [j for j in jobs if not isinstance(j, str) or j not in JOBS]
        if unknown:
            errors.append(f"unknown jobs {unknown}; allowed: {sorted(JOBS)}")
        if len(set(map(str, jobs))) != len(jobs):
            errors.append("jobs must not repeat")
    for key in ("preview", "media"):
        value = card.get(key)
        if isinstance(value, str) and Path(value).suffix.lower() in VIDEO_SUFFIXES:
            errors.append(f"{key} points at a video file; keep original clips out of library cards")
    return errors + check_moments(card.get("moments", []), manifest)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("card", type=Path, help="candidate card (.json or .md)")
    parser.add_argument("--manifest", type=Path, help="manifest.json from contact_sheet.py")
    args = parser.parse_args(argv)
    try:
        card = load_card(args.card)
        manifest = load_manifest(args.manifest) if args.manifest else None
    except InputError as error:
        print(f"UNAVAILABLE: {error}")
        return 2
    errors = check_card(card, manifest)
    for error in errors:
        print(f"FAIL: {error}")
    print(f"{len(errors)} problems" if errors else "OK: card is well formed; accuracy is unchecked")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
