#!/usr/bin/env python3
"""Stdlib state, rubric scorer, blind X/Y pairer, plateau decider, and offline board for visual target loops.

Zero network calls, zero local servers, and zero external dependencies.
Exit 0: PASS / valid command, 1: validation/contract error, 2: missing or unavailable input.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import os
from pathlib import Path
import random
import re
import shutil
import stat
import struct
import sys
import tempfile

MAX_JSON_BYTES = 256 * 1024
MAX_IMAGE_BYTES = 16 * 1024 * 1024
MAX_BOARD_BYTES = 32 * 1024 * 1024
ID_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_-]{0,63}$")


def _unique_object(pairs: list[tuple[str, object]]) -> dict:
    out: dict = {}
    for k, v in pairs:
        if k in out:
            raise ValueError(f"duplicate JSON key: {k!r}")
        out[k] = v
    return out


def _read_json_file(path: Path) -> dict | list:
    if path.is_symlink():
        raise ValueError(f"refusing symlink JSON path: {path}")
    raw = path.read_bytes()
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError(f"JSON file exceeds {MAX_JSON_BYTES} bytes: {path}")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_unique_object)


def _atomic_write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(prefix=f".{path.name}.", dir=str(path.parent))
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            handle.write(text)
        os.replace(tmp_name, path)
    finally:
        if Path(tmp_name).exists():
            Path(tmp_name).unlink(missing_ok=True)


def _check_safe_regular_file(path: Path, base: Path | None = None) -> Path:
    if base is not None:
        base_real = base.resolve()
        candidate = base_real / path if not path.is_absolute() else path
        cur = base_real
        if not path.is_absolute():
            for part in path.parts:
                cur = cur / part
                if cur.is_symlink():
                    raise ValueError(f"refusing symlink path segment in {path}")
        resolved = candidate.resolve()
        if not resolved.is_relative_to(base_real):
            raise ValueError(f"path escapes base directory: {path}")
    else:
        if path.is_symlink():
            raise ValueError(f"refusing symlink path: {path}")
        resolved = path.resolve()
    if not resolved.is_file() or not stat.S_ISREG(resolved.stat().st_mode):
        raise FileNotFoundError(f"missing regular file: {path}")
    return resolved


def inspect_image(path: Path, base: Path | None = None) -> dict:
    resolved = _check_safe_regular_file(path, base=base)
    size = resolved.stat().st_size
    if size > MAX_IMAGE_BYTES or size < 12:
        raise ValueError(f"image size out of range (12..{MAX_IMAGE_BYTES} bytes): {path}")
    data = resolved.read_bytes()
    if data[:8] == b"\x89PNG\r\n\x1a\n" and len(data) >= 24 and data[12:16] == b"IHDR":
        mime = "image/png"
        w, h = struct.unpack(">II", data[16:24])
    elif data[:3] == b"\xff\xd8\xff":
        mime = "image/jpeg"
        w, h = _jpeg_dims(data)
    elif data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        mime = "image/webp"
        w, h = 0, 0
    else:
        raise ValueError(f"unsupported image format (expected PNG, JPEG, or WebP): {path}")
    digest = hashlib.sha256(data).hexdigest()
    return {
        "path": str(resolved),
        "rel_or_input": str(path),
        "mime": mime,
        "bytes": size,
        "width": w,
        "height": h,
        "sha256": digest,
    }


def _jpeg_dims(data: bytes) -> tuple[int, int]:
    i = 2
    while i + 4 <= len(data):
        while i < len(data) and data[i] == 0xFF:
            i += 1
        if i >= len(data):
            break
        marker = data[i]
        i += 1
        if marker in (0x01, 0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            continue
        if i + 2 > len(data):
            break
        seg_len = struct.unpack(">H", data[i : i + 2])[0]
        if marker in (0xC0, 0xC1, 0xC2, 0xC3) and i + 7 <= len(data):
            h, w = struct.unpack(">HH", data[i + 3 : i + 7])
            return w, h
        i += seg_len
    return 0, 0


def validate_rubric(rubric: dict) -> dict:
    if not isinstance(rubric, dict):
        raise ValueError("rubric must be a JSON object")
    criteria = rubric.get("criteria")
    if not isinstance(criteria, list) or not criteria:
        raise ValueError("rubric requires a non-empty 'criteria' list")
    parsed_criteria = []
    seen: set[str] = set()
    raw_max_sum = 0.0
    for item in criteria:
        if not isinstance(item, dict):
            raise ValueError("each criterion must be an object")
        cid = item.get("id")
        if not isinstance(cid, str) or not ID_RE.match(cid) or cid in seen:
            raise ValueError(f"invalid or duplicate criterion id: {cid!r}")
        seen.add(cid)
        cmax = float(item.get("max", 0))
        if cmax <= 0:
            raise ValueError(f"criterion {cid!r} max must be > 0")
        raw_max_sum += cmax
        parsed_criteria.append({
            "id": cid,
            "max": cmax,
            "anchors": str(item.get("anchors", "")),
        })
    scale_to = float(rubric.get("scale_to", raw_max_sum))
    bar = float(rubric.get("bar", scale_to * 0.8))
    step = float(rubric.get("step", scale_to * 0.05))
    noise = float(rubric.get("noise", step))
    stall_rounds = int(rubric.get("stall_rounds", 2))
    max_rounds = int(rubric.get("max_rounds", 8))
    if scale_to <= 0 or bar <= 0 or bar > scale_to or step <= 0 or noise < 0 or stall_rounds < 1 or max_rounds < 1:
        raise ValueError("invalid rubric thresholds (scale_to, bar, step, noise, stall_rounds, max_rounds)")
    return {
        "criteria": parsed_criteria,
        "raw_max_sum": round(raw_max_sum, 6),
        "scale_to": round(scale_to, 6),
        "bar": round(bar, 6),
        "step": round(step, 6),
        "noise": round(noise, 6),
        "stall_rounds": stall_rounds,
        "max_rounds": max_rounds,
    }


def lock_state(
    state_path: Path,
    targets: dict[str, Path],
    rubric_data: dict,
    context_data: dict | None = None,
    force: bool = False,
) -> dict:
    if state_path.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {state_path} (pass --force)")
    if not targets:
        raise ValueError("at least one --target VIEW=PATH is required")
    rubric = validate_rubric(rubric_data)
    locked_targets = {}
    for view, path in sorted(targets.items()):
        if not ID_RE.match(view):
            raise ValueError(f"invalid view id: {view!r}")
        locked_targets[view] = inspect_image(path)
    state = {
        "version": 1,
        "targets": locked_targets,
        "rubric": rubric,
        "context": context_data or {},
        "best_round": None,
        "best_score": None,
        "rounds": [],
    }
    _atomic_write_text(state_path, json.dumps(state, indent=2) + "\n")
    return state


def score_judge_verdict(judge: dict, rubric: dict, valid_views: set[str]) -> dict:
    if not isinstance(judge, dict):
        raise ValueError("judge verdict must be an object")
    jid = judge.get("judge_id")
    if not isinstance(jid, str) or not ID_RE.match(jid):
        raise ValueError(f"invalid judge_id: {jid!r}")
    raw_scores = judge.get("scores")
    if not isinstance(raw_scores, dict):
        raise ValueError(f"judge {jid}: missing 'scores' object")
    crit_map = {c["id"]: c["max"] for c in rubric["criteria"]}
    if set(raw_scores.keys()) != set(crit_map.keys()):
        raise ValueError(f"judge {jid}: scores keys {sorted(raw_scores)} do not match rubric {sorted(crit_map)}")
    checked_scores = {}
    raw_sum = 0.0
    for cid, cmax in crit_map.items():
        val = float(raw_scores[cid])
        if val < 0.0 or val > cmax:
            raise ValueError(f"judge {jid}: score {cid}={val} outside [0, {cmax}]")
        checked_scores[cid] = round(val, 6)
        raw_sum += val
    normalized = (raw_sum / rubric["raw_max_sum"]) * rubric["scale_to"]
    faults_in = judge.get("faults", [])
    if not isinstance(faults_in, list):
        raise ValueError(f"judge {jid}: 'faults' must be a list")
    faults = []
    for f in faults_in:
        if not isinstance(f, dict):
            raise ValueError(f"judge {jid}: each fault must be an object")
        view = f.get("view", "")
        if valid_views and view not in valid_views:
            raise ValueError(f"judge {jid}: fault references unknown view {view!r}")
        region = str(f.get("region", "")).strip()
        problem = str(f.get("problem", "")).strip()
        fix = str(f.get("concrete_fix", "")).strip()
        if not region or not problem or not fix:
            raise ValueError(f"judge {jid}: fault requires non-empty region, problem, and concrete_fix")
        faults.append({"view": view, "region": region, "problem": problem, "concrete_fix": fix})
    return {
        "judge_id": jid,
        "model": str(judge.get("model", "unknown")),
        "family": str(judge.get("family", "unknown")),
        "independent": bool(judge.get("independent", False)),
        "scores": checked_scores,
        "raw_total": round(raw_sum, 6),
        "normalized_total": round(normalized, 6),
        "faults": faults,
    }


def _fault_signature(judges: list[dict]) -> str | None:
    if not judges:
        return None
    lowest = min(judges, key=lambda j: j["normalized_total"])
    if not lowest["faults"]:
        return None
    top = lowest["faults"][0]
    norm_region = re.sub(r"\s+", " ", top["region"].strip().lower())
    return f"{top['view']}::{norm_region}"


def compute_decision(state: dict, round_idx: int | None = None) -> dict:
    rounds = state["rounds"]
    if not rounds:
        raise ValueError("no rounds recorded yet")
    idx = len(rounds) - 1 if round_idx is None else next(
        (i for i, r in enumerate(rounds) if r["round"] == round_idx),
        -1,
    )
    if idx < 0:
        raise ValueError(f"round {round_idx} not found")
    cur = rounds[idx]
    rubric = state["rubric"]
    score = cur["round_score"]
    spread = cur["spread"]
    prior = rounds[:idx]
    prior_kept = [r for r in prior if r["decision"]["action"] == "keep"]
    best_before = max((r["round_score"] for r in prior_kept), default=None)
    best_round_before = max(prior_kept, key=lambda r: r["round_score"])["round"] if prior_kept else None

    if score >= rubric["bar"]:
        action = "done"
        reason = f"score {score} meets frozen bar {rubric['bar']}"
    elif cur["round"] >= rubric["max_rounds"]:
        action = "stop-at-bound"
        reason = f"reached max_rounds ({rubric['max_rounds']}) below bar {rubric['bar']}"
    else:
        prior_pivot = bool(prior and prior[-1]["decision"]["action"] == "pivot")
        delta_from_best = None if best_before is None else round(score - best_before, 6)
        stalled_steps = 0
        prev_best = None
        for r in rounds[: idx + 1]:
            if prev_best is None:
                prev_best = r["round_score"]
                stalled_steps = 0
            elif r["round_score"] >= prev_best + rubric["step"]:
                prev_best = r["round_score"]
                stalled_steps = 0
            else:
                stalled_steps += 1
        repeated_top_fault = (
            bool(prior)
            and cur.get("top_fault_key") is not None
            and cur.get("top_fault_key") == prior[-1].get("top_fault_key")
            and (delta_from_best is None or delta_from_best < rubric["step"])
        )
        post_pivot_stall = (prior_pivot or cur.get("pivot_applied", False)) and (
            delta_from_best is not None and delta_from_best < rubric["step"]
        )
        if post_pivot_stall:
            action = "stalled-ask-user"
            reason = f"post-pivot gain ({delta_from_best}) remained below step {rubric['step']}"
        elif spread > rubric["noise"] and best_before is not None and abs(score - best_before) <= rubric["noise"]:
            action = "pair-needed"
            reason = f"inter-judge spread {spread} exceeds noise {rubric['noise']} near best {best_before}"
        elif stalled_steps >= rubric["stall_rounds"] or repeated_top_fault:
            action = "pivot"
            reason = (
                f"same top fault repeated ({cur.get('top_fault_key')})"
                if repeated_top_fault
                else f"{stalled_steps} rounds without gain >= {rubric['step']}"
            )
        elif best_before is not None and score < best_before - rubric["noise"]:
            action = "revert"
            reason = f"score {score} regressed below best {best_before} minus noise {rubric['noise']}"
        elif best_before is not None and abs(score - best_before) <= rubric["noise"] and spread > 0:
            action = "pair-needed"
            reason = f"delta {delta_from_best} lies within judge noise {rubric['noise']}"
        else:
            action = "keep"
            reason = "initial baseline recorded" if best_before is None else f"improved best score {best_before} -> {score}"

    return {
        "action": action,
        "round": cur["round"],
        "round_score": score,
        "spread": spread,
        "best_before": best_before,
        "best_round_before": best_round_before,
        "independent_panel": cur["independent_panel"],
        "reason": reason,
    }


def record_round(
    state_path: Path,
    round_num: int,
    captures_data: dict,
    judges_data: list,
    pivot_applied: bool = False,
) -> dict:
    state = _read_json_file(state_path)
    if not isinstance(state, dict) or "rubric" not in state or "targets" not in state:
        raise ValueError("invalid state file")
    if any(r["round"] == round_num for r in state["rounds"]):
        raise ValueError(f"round {round_num} already recorded")
    if not isinstance(captures_data, dict):
        raise ValueError("captures payload must be an object")
    locked_ctx = state.get("context") or {}
    cap_ctx = captures_data.get("context") or {}
    if locked_ctx and cap_ctx != locked_ctx:
        raise ValueError(f"capture context {cap_ctx} differs from locked context {locked_ctx}")
    views = captures_data.get("views")
    if not isinstance(views, dict) or not views:
        raise ValueError("captures payload requires a non-empty 'views' mapping")
    locked_views = set(state["targets"].keys())
    if not locked_views.issubset(set(views.keys())):
        missing = sorted(locked_views - set(views.keys()))
        raise ValueError(f"captures missing locked target view(s): {', '.join(missing)}")
    inspected_views = {}
    for view, raw_path in sorted(views.items()):
        if not ID_RE.match(view):
            raise ValueError(f"invalid capture view id: {view!r}")
        inspected_views[view] = inspect_image(Path(str(raw_path)))

    if not isinstance(judges_data, list) or not judges_data:
        raise ValueError("judges payload must be a non-empty JSON list")
    rubric = state["rubric"]
    scored = [score_judge_verdict(j, rubric, set(inspected_views.keys())) for j in judges_data]
    totals = [j["normalized_total"] for j in scored]
    round_score = round(min(totals), 6)
    spread = round(max(totals) - min(totals), 6)
    families = {j["family"] for j in scored if j["family"] and j["family"] != "unknown"}
    independent_panel = len(scored) >= 2 and all(j["independent"] for j in scored) and len(families) >= 2

    entry = {
        "round": round_num,
        "pivot_applied": pivot_applied,
        "captures": inspected_views,
        "judges": scored,
        "round_score": round_score,
        "spread": spread,
        "independent_panel": independent_panel,
        "top_fault_key": _fault_signature(scored),
    }
    state["rounds"].append(entry)
    decision = compute_decision(state, round_num)
    entry["decision"] = decision
    if decision["action"] in ("keep", "done") and (
        state["best_score"] is None or round_score >= state["best_score"]
    ):
        state["best_score"] = round_score
        state["best_round"] = round_num
    _atomic_write_text(state_path, json.dumps(state, indent=2) + "\n")
    return decision


def pair_images(
    left: Path,
    right: Path,
    packet_dir: Path,
    key_out: Path,
    seed: int | None = None,
    force: bool = False,
) -> dict:
    left_info = inspect_image(left)
    right_info = inspect_image(right)
    packet_real = packet_dir.resolve()
    key_real = key_out.resolve()
    if key_real.is_relative_to(packet_real):
        raise ValueError("key-out must sit strictly outside packet-dir so blind judges cannot read it")
    if packet_real.exists() and any(packet_real.iterdir()) and not force:
        raise FileExistsError(f"refusing to overwrite non-empty {packet_dir} (pass --force)")
    if key_real.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {key_out} (pass --force)")
    packet_real.mkdir(parents=True, exist_ok=True)
    rng = random.Random(seed)
    swap = rng.random() >= 0.5
    assign = {"X": ("right", right_info), "Y": ("left", left_info)} if swap else {"X": ("left", left_info), "Y": ("right", right_info)}
    packets = {}
    for label, (side, info) in assign.items():
        ext = Path(info["path"]).suffix.lower() or ".png"
        dst = packet_real / f"{label}{ext}"
        shutil.copyfile(info["path"], dst)
        packets[label] = str(dst)
    key_payload = {
        "version": 1,
        "seed": seed,
        "mapping": {label: {"side": side, "sha256": info["sha256"], "source": info["path"]} for label, (side, info) in assign.items()},
        "packets": packets,
    }
    _atomic_write_text(key_real, json.dumps(key_payload, indent=2) + "\n")
    return {"packet_dir": str(packet_real), "packets": packets, "key_out": str(key_real)}


def unpair_winner(key_path: Path, winner: str) -> dict:
    if winner not in ("X", "Y"):
        raise ValueError("winner must be 'X' or 'Y'")
    key_data = _read_json_file(key_path)
    if not isinstance(key_data, dict) or "mapping" not in key_data:
        raise ValueError("invalid pair key file")
    entry = key_data["mapping"][winner]
    return {"winner_label": winner, "side": entry["side"], "sha256": entry["sha256"], "source": entry["source"]}


def _encode_data_uri(info: dict) -> tuple[str, int]:
    resolved = _check_safe_regular_file(Path(info["path"]))
    raw = resolved.read_bytes()
    return f"data:{info['mime']};base64,{base64.b64encode(raw).decode('ascii')}", len(raw)


def build_board(state_path: Path, out_html: Path, force: bool = False) -> dict:
    if out_html.exists() and not force:
        raise FileExistsError(f"refusing to overwrite {out_html} (pass --force)")
    state = _read_json_file(state_path)
    if not isinstance(state, dict) or "targets" not in state or "rounds" not in state:
        raise ValueError("invalid state file")
    rounds = state["rounds"]
    baseline = rounds[0] if rounds else None
    best_round = next((r for r in rounds if r["round"] == state.get("best_round")), None) or (rounds[-1] if rounds else None)

    total_bytes = 0
    sections = []
    for view, t_info in sorted(state["targets"].items()):
        cards = []
        slots = [("Target", t_info)]
        if baseline and view in baseline["captures"]:
            slots.append((f"Baseline (R{baseline['round']}, {baseline['round_score']})", baseline["captures"][view]))
        if best_round and best_round is not baseline and view in best_round["captures"]:
            slots.append((f"Best/Current (R{best_round['round']}, {best_round['round_score']})", best_round["captures"][view]))
        for label, info in slots:
            uri, sz = _encode_data_uri(info)
            total_bytes += sz
            if total_bytes > MAX_BOARD_BYTES:
                raise ValueError(f"embedded images exceed {MAX_BOARD_BYTES} bytes budget")
            cards.append(
                f"<figure><figcaption>{html.escape(label)}</figcaption>"
                f"<img src=\"{uri}\" alt=\"{html.escape(view + ' ' + label)}\"></figure>"
            )
        sections.append(f"<section><h2>{html.escape(view)}</h2><div class=\"row\">{''.join(cards)}</div></section>")

    rows = []
    for r in rounds:
        dec = r.get("decision", {})
        rows.append(
            "<tr>"
            f"<td>{r['round']}</td>"
            f"<td>{r['round_score']}</td>"
            f"<td>{r['spread']}</td>"
            f"<td>{html.escape(str(r.get('independent_panel', False)))}</td>"
            f"<td>{html.escape(str(dec.get('action', '')))}</td>"
            f"<td>{html.escape(str(dec.get('reason', '')))}</td>"
            "</tr>"
        )
    doc = (
        "<!doctype html><html lang=\"en\"><head><meta charset=\"utf-8\">"
        "<title>Visual Target Loop Board</title>"
        "<style>body{font-family:system-ui,sans-serif;margin:24px;background:#111;color:#eee}"
        ".row{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:12px}"
        "figure{margin:0;background:#1c1c1c;padding:10px;border-radius:8px}"
        "img{max-width:100%;height:auto;display:block;border-radius:4px}"
        "table{width:100%;border-collapse:collapse;margin-top:20px}"
        "th,td{border:1px solid #333;padding:8px;text-align:left;font-size:14px}</style></head><body>"
        f"<h1>Visual Target Convergence Board (bar {state['rubric']['bar']} / {state['rubric']['scale_to']})</h1>"
        + "".join(sections)
        + "<h2>Round Ledger</h2><table><thead><tr><th>Round</th><th>Min Score</th><th>Spread</th><th>Independent</th><th>Decision</th><th>Reason</th></tr></thead>"
        + f"<tbody>{''.join(rows)}</tbody></table></body></html>\n"
    )
    _atomic_write_text(out_html, doc)
    return {"status": "PASS", "board": str(out_html.resolve()), "rounds": len(rounds), "best_score": state.get("best_score")}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_lock = sub.add_parser("lock")
    p_lock.add_argument("--state", required=True, type=Path)
    p_lock.add_argument("--target", action="append", required=True, help="VIEW=PATH")
    p_lock.add_argument("--rubric", required=True, type=Path)
    p_lock.add_argument("--context", type=Path)
    p_lock.add_argument("--force", action="store_true")

    p_rec = sub.add_parser("record")
    p_rec.add_argument("--state", required=True, type=Path)
    p_rec.add_argument("--round", required=True, type=int)
    p_rec.add_argument("--captures", required=True, type=Path)
    p_rec.add_argument("--judges", required=True, type=Path)
    p_rec.add_argument("--pivot-applied", action="store_true")

    p_dec = sub.add_parser("decide")
    p_dec.add_argument("--state", required=True, type=Path)
    p_dec.add_argument("--round", type=int)

    p_pair = sub.add_parser("pair")
    p_pair.add_argument("--left", required=True, type=Path)
    p_pair.add_argument("--right", required=True, type=Path)
    p_pair.add_argument("--packet-dir", required=True, type=Path)
    p_pair.add_argument("--key-out", required=True, type=Path)
    p_pair.add_argument("--seed", type=int)
    p_pair.add_argument("--force", action="store_true")

    p_unpair = sub.add_parser("unpair")
    p_unpair.add_argument("--key", required=True, type=Path)
    p_unpair.add_argument("--winner", required=True, choices=("X", "Y"))

    p_board = sub.add_parser("board")
    p_board.add_argument("--state", required=True, type=Path)
    p_board.add_argument("--out", required=True, type=Path)
    p_board.add_argument("--force", action="store_true")

    args = parser.parse_args(argv)
    try:
        if args.cmd == "lock":
            targets = {}
            for item in args.target:
                if "=" not in item:
                    raise ValueError(f"--target expects VIEW=PATH, got {item!r}")
                view, path = item.split("=", 1)
                targets[view.strip()] = Path(path.strip())
            ctx = _read_json_file(args.context) if args.context else None
            out = lock_state(args.state, targets, _read_json_file(args.rubric), context_data=ctx, force=args.force)
        elif args.cmd == "record":
            out = record_round(args.state, args.round, _read_json_file(args.captures), _read_json_file(args.judges), pivot_applied=args.pivot_applied)
        elif args.cmd == "decide":
            out = compute_decision(_read_json_file(args.state), args.round)
        elif args.cmd == "pair":
            out = pair_images(args.left, args.right, args.packet_dir, args.key_out, seed=args.seed, force=args.force)
        elif args.cmd == "unpair":
            out = unpair_winner(args.key, args.winner)
        else:
            out = build_board(args.state, args.out, force=args.force)
    except FileNotFoundError as exc:
        print(json.dumps({"status": "UNAVAILABLE", "error": str(exc)}, indent=2))
        return 2
    except (OSError, ValueError) as exc:
        print(json.dumps({"status": "ERROR", "error": str(exc)}, indent=2))
        return 1
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
