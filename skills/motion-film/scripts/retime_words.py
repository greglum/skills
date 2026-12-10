#!/usr/bin/env python3
"""Map scratch narration word timestamps to final narration timestamps via monotone word anchors."""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
import re
import sys

TOKEN_RE = re.compile(r"[^a-z0-9]+")


def normalize_word(text: str) -> str:
    return TOKEN_RE.sub("", str(text).lower())


def load_words(payload: object, label: str) -> list[dict]:
    items = payload.get("words") if isinstance(payload, dict) else payload
    if not isinstance(items, list):
        raise ValueError(f"{label} must be a JSON list or dict with a 'words' list")
    words: list[dict] = []
    for idx, entry in enumerate(items):
        if not isinstance(entry, dict):
            raise ValueError(f"{label}[{idx}] must be an object")
        text = str(entry.get("word", ""))
        norm = normalize_word(text)
        start = float(entry["start"])
        end = float(entry["end"])
        if not (math.isfinite(start) and math.isfinite(end)) or start < 0 or end < start:
            raise ValueError(f"{label}[{idx}] has invalid timestamps start={start}, end={end}")
        if norm:
            words.append({"orig_index": idx, "word": text, "norm": norm, "start": start, "end": end})
    if not words:
        raise ValueError(f"{label} contains zero normalized word tokens")
    return words


def lcs_word_pairs(scratch: list[dict], final: list[dict]) -> list[tuple[int, int]]:
    n, m = len(scratch), len(final)
    if n * m > 4_000_000:
        raise ValueError(f"transcript matrix too large ({n} x {m}); split by scene before aligning")
    dp = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        s_tok = scratch[i]["norm"]
        row = dp[i]
        below = dp[i + 1]
        for j in range(m - 1, -1, -1):
            if s_tok == final[j]["norm"]:
                row[j] = 1 + below[j + 1]
            else:
                row[j] = below[j] if below[j] >= row[j + 1] else row[j + 1]

    pairs: list[tuple[int, int]] = []
    i = j = 0
    while i < n and j < m:
        if scratch[i]["norm"] == final[j]["norm"]:
            pairs.append((i, j))
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    return pairs


def build_anchors(scratch: list[dict], final: list[dict], pairs: list[tuple[int, int]]) -> list[dict]:
    raw_points: list[tuple[float, float, str]] = []
    for si, fi in pairs:
        raw_points.append((scratch[si]["start"], final[fi]["start"], scratch[si]["word"]))
    if pairs:
        ls, lf = pairs[-1]
        if scratch[ls]["end"] > scratch[ls]["start"] and final[lf]["end"] > final[lf]["start"]:
            raw_points.append((scratch[ls]["end"], final[lf]["end"], f"{scratch[ls]['word']}:end"))

    anchors: list[dict] = []
    for s_t, f_t, tok in raw_points:
        if not anchors:
            anchors.append({"scratch_sec": round(s_t, 6), "final_sec": round(f_t, 6), "token": tok})
            continue
        prev = anchors[-1]
        if s_t > prev["scratch_sec"] and f_t >= prev["final_sec"]:
            anchors.append({"scratch_sec": round(s_t, 6), "final_sec": round(f_t, 6), "token": tok})
    return anchors


def map_time(t: float, anchors: list[dict]) -> float:
    if t <= anchors[0]["scratch_sec"]:
        return round(t + (anchors[0]["final_sec"] - anchors[0]["scratch_sec"]), 6)
    if t >= anchors[-1]["scratch_sec"]:
        return round(t + (anchors[-1]["final_sec"] - anchors[-1]["scratch_sec"]), 6)
    for k in range(len(anchors) - 1):
        a0, a1 = anchors[k], anchors[k + 1]
        s0, s1 = a0["scratch_sec"], a1["scratch_sec"]
        if s0 <= t <= s1:
            ratio = (t - s0) / (s1 - s0)
            f0, f1 = a0["final_sec"], a1["final_sec"]
            return round(f0 + ratio * (f1 - f0), 6)
    return round(t, 6)


def find_unmatched_spans(words: list[dict], matched_indices: set[int], side: str) -> list[dict]:
    spans: list[dict] = []
    run: list[dict] = []
    for idx, w in enumerate(words):
        if idx not in matched_indices:
            run.append(w)
        elif run:
            spans.append(
                {
                    "side": side,
                    "start_sec": round(run[0]["start"], 6),
                    "end_sec": round(run[-1]["end"], 6),
                    "duration_sec": round(run[-1]["end"] - run[0]["start"], 6),
                    "words": [r["word"] for r in run],
                }
            )
            run = []
    if run:
        spans.append(
            {
                "side": side,
                "start_sec": round(run[0]["start"], 6),
                "end_sec": round(run[-1]["end"], 6),
                "duration_sec": round(run[-1]["end"] - run[0]["start"], 6),
                "words": [r["word"] for r in run],
            }
        )
    return spans


def remap_cues(raw_cues: object, anchors: list[dict]) -> list[dict]:
    items = raw_cues.get("cues") if isinstance(raw_cues, dict) else raw_cues
    if not isinstance(items, list):
        raise ValueError("cues must be a JSON list or dict with a 'cues' list")
    remapped: list[dict] = []
    for idx, item in enumerate(items):
        if not isinstance(item, dict):
            raise ValueError(f"cues[{idx}] must be an object")
        out = dict(item)
        if "time" in item:
            t_val = float(item["time"])
            if not math.isfinite(t_val):
                raise ValueError(f"cues[{idx}].time must be finite")
            out["scratch_time"] = t_val
            out["time"] = map_time(t_val, anchors)
        if "start" in item and "end" in item:
            s_val = float(item["start"])
            e_val = float(item["end"])
            if not (math.isfinite(s_val) and math.isfinite(e_val)) or e_val < s_val:
                raise ValueError(f"cues[{idx}] has invalid start/end")
            out["scratch_start"] = s_val
            out["scratch_end"] = e_val
            out["start"] = map_time(s_val, anchors)
            out["end"] = map_time(e_val, anchors)
        remapped.append(out)
    return remapped


def align_transcripts(
    scratch_raw: object,
    final_raw: object,
    *,
    cues_raw: object | None = None,
    min_coverage: float = 0.6,
    max_unmatched_sec: float = 2.0,
) -> dict:
    scratch = load_words(scratch_raw, "scratch")
    final = load_words(final_raw, "final")
    pairs = lcs_word_pairs(scratch, final)
    anchors = build_anchors(scratch, final, pairs)
    coverage = round(len(pairs) / len(scratch), 4)
    s_matched = {si for si, _ in pairs}
    f_matched = {fi for _, fi in pairs}
    unmatched = find_unmatched_spans(scratch, s_matched, "scratch") + find_unmatched_spans(final, f_matched, "final")
    long_unmatched = [span for span in unmatched if span["duration_sec"] > max_unmatched_sec]

    failures: list[str] = []
    if len(anchors) < 2:
        failures.append(f"fewer than 2 monotone word anchors ({len(anchors)})")
    if coverage < min_coverage:
        failures.append(f"word coverage {coverage} below {min_coverage}")
    if long_unmatched:
        failures.append(f"{len(long_unmatched)} unmatched span(s) exceed {max_unmatched_sec}s")

    remapped = remap_cues(cues_raw, anchors) if (cues_raw is not None and anchors) else None
    status = "FAIL" if failures else "PASS"
    return {
        "status": status,
        "coverage_ratio": coverage,
        "matched_words": len(pairs),
        "scratch_words": len(scratch),
        "final_words": len(final),
        "anchors": anchors,
        "unmatched_spans": unmatched,
        "long_unmatched_spans": long_unmatched,
        "remapped_cues": remapped,
        "failures": failures,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scratch", type=Path, required=True, help="JSON word timestamps from scratch narration")
    parser.add_argument("--final", type=Path, required=True, help="JSON word timestamps from final narration")
    parser.add_argument("--cues", type=Path, default=None, help="Optional JSON cue timestamps to remap onto final clock")
    parser.add_argument("--min-coverage", type=float, default=0.6, help="Minimum fraction of scratch words matched (default 0.6)")
    parser.add_argument("--max-unmatched-sec", type=float, default=2.0, help="Maximum tolerated unmatched speech span in seconds (default 2.0)")
    parser.add_argument("--out", type=Path, default=None, help="Optional output JSON path")
    args = parser.parse_args(argv)

    try:
        if not math.isfinite(args.min_coverage) or not (0.0 < args.min_coverage <= 1.0):
            raise ValueError("--min-coverage must be in (0, 1]")
        if not math.isfinite(args.max_unmatched_sec) or args.max_unmatched_sec <= 0:
            raise ValueError("--max-unmatched-sec must be positive")
        scratch_raw = json.loads(args.scratch.read_text(encoding="utf-8"))
        final_raw = json.loads(args.final.read_text(encoding="utf-8"))
        cues_raw = json.loads(args.cues.read_text(encoding="utf-8")) if args.cues is not None else None
        report = align_transcripts(
            scratch_raw,
            final_raw,
            cues_raw=cues_raw,
            min_coverage=args.min_coverage,
            max_unmatched_sec=args.max_unmatched_sec,
        )
    except (OSError, json.JSONDecodeError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}, indent=2))
        return 2

    payload = json.dumps(report, indent=2)
    if args.out is not None:
        args.out.parent.mkdir(parents=True, exist_ok=True)
        args.out.write_text(payload + "\n", encoding="utf-8")
    print(payload)
    return 1 if report["status"] == "FAIL" else 0


if __name__ == "__main__":
    raise SystemExit(main())
