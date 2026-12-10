#!/usr/bin/env python3
"""Portable UCS + FLAC + Markdown-card music library CLI with commercial clearance and ffmpeg clip export."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

SCRIPT_DIR = str(Path(__file__).resolve().parent)
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import audio_qa
from library_cards import (
    ALLOWED_LICENSES,
    FILE_KEYS,
    KEY_RE,
    SHA256_RE,
    SLUG_RE,
    TIMESIG_RE,
    TRACK_ID_RE,
    UCS_CATID_RE,
    UNCLEARED_LICENSES,
    _atomic_write_text,
    _build_vorbis_tags,
    _encode_flac,
    _encode_m4a,
    _format_yaml_value,
    _load_cards,
    _parse_scalar,
    _primary_relpath,
    _safe_audio_relpath,
    _sha256_file,
    _split_csv,
    _write_credits,
    dump_card,
    parse_card,
    resolve_library,
    validate_meta,
)


def cmd_search(args: argparse.Namespace) -> tuple[int, dict]:
    lib_root = resolve_library(args.library)
    try:
        cards = _load_cards(lib_root)
    except (OSError, ValueError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}

    tokens = [t.strip().lower() for t in re.split(r"[\s,]+", args.query or "") if t.strip()]
    want_moods = set(_split_csv(args.mood))
    want_inst = set(_split_csv(args.instrument))
    want_tags = set(_split_csv(args.tag))
    want_uses = set(_split_csv(args.use))

    scored: list[tuple[float, dict]] = []
    for _, m in cards:
        if not args.include_uncleared and not m["commercial_use_cleared"]:
            continue
        if args.genre and m["genre"] != args.genre.lower():
            continue
        if args.subgenre and m.get("subgenre") != args.subgenre.lower():
            continue
        if args.bpm_min is not None and m["bpm"] < args.bpm_min:
            continue
        if args.bpm_max is not None and m["bpm"] > args.bpm_max:
            continue
        if args.key and m["key"].lower() != args.key.lower():
            continue
        if args.min_duration is not None and m["duration_s"] < args.min_duration:
            continue
        if args.max_duration is not None and m["duration_s"] > args.max_duration:
            continue
        if args.loopable and not m["loopable"]:
            continue
        if want_moods and not want_moods.issubset(set(m["moods"])):
            continue
        if want_inst and not want_inst.issubset(set(m["instruments"])):
            continue
        if want_tags and not want_tags.issubset(set(m["tags"])):
            continue
        if want_uses and not want_uses.issubset(set(m["recommended_uses"])):
            continue

        indexed_blob = " ".join([
            m["id"].lower(),
            m["ucs_catid"].lower(),
            m["title"].lower(),
            m["genre"].lower(),
            (m.get("subgenre") or "").lower(),
            *m["moods"],
            *m["instruments"],
            *m["tags"],
            *m["recommended_uses"],
        ])
        if tokens and not all(tok in indexed_blob for tok in tokens):
            continue
        score = float(len(tokens) * 2 + len(want_moods) + len(want_inst) + len(want_tags) + len(want_uses))
        if args.bpm_target is not None:
            score -= abs(float(m["bpm"]) - args.bpm_target) * 0.05
        scored.append((score, m))

    scored.sort(key=lambda item: (-item[0], item[1]["id"]))
    matches = []
    for score, m in scored[: args.limit]:
        rel = _primary_relpath(m["files"])
        matches.append({
            "id": m["id"],
            "title": m["title"],
            "ucs_catid": m["ucs_catid"],
            "genre": m["genre"],
            "subgenre": m.get("subgenre"),
            "bpm": m["bpm"],
            "key": m["key"],
            "duration_s": m["duration_s"],
            "loopable": m["loopable"],
            "commercial_use_cleared": m["commercial_use_cleared"],
            "license": m["license"],
            "master_path": str((lib_root / rel).resolve()),
            "score": round(score, 3),
        })
    return 0, {"status": "match" if matches else "no-match", "library": str(lib_root), "matches": matches}


def cmd_list(args: argparse.Namespace) -> tuple[int, dict]:
    lib_root = resolve_library(args.library)
    try:
        cards = _load_cards(lib_root)
    except (OSError, ValueError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}
    tracks = []
    for _, m in cards:
        if args.genre and m["genre"] != args.genre.lower():
            continue
        if args.cleared_only and not m["commercial_use_cleared"]:
            continue
        if args.loopable and not m["loopable"]:
            continue
        tracks.append({
            "id": m["id"],
            "title": m["title"],
            "genre": m["genre"],
            "subgenre": m.get("subgenre"),
            "bpm": m["bpm"],
            "key": m["key"],
            "duration_s": m["duration_s"],
            "loopable": m["loopable"],
            "commercial_use_cleared": m["commercial_use_cleared"],
            "loudness_lufs": m.get("loudness_lufs"),
        })
    return 0, {"status": "PASS", "library": str(lib_root), "count": len(tracks), "tracks": tracks}


def cmd_register(args: argparse.Namespace) -> tuple[int, dict]:
    lib_root = resolve_library(args.library)
    try:
        raw_lib = resolve_library(args.library)
        audio_qa.ensure_not_symlink(raw_lib)
        raw_src = (args.wav or args.flac).expanduser()
        audio_qa.ensure_not_symlink(raw_src)
        src_audio = raw_src.resolve(strict=True)
        if not src_audio.is_file():
            raise ValueError("source audio must be a regular file")
        lib_root = raw_lib
        card_path = lib_root / "cards" / f"{args.id}.md"
        if card_path.exists() and not args.update:
            raise ValueError(f"track {args.id} already exists (pass --update to replace)")
        if args.license in UNCLEARED_LICENSES and args.commercial_cleared:
            raise ValueError(f"commercial_use_cleared cannot be true with license {args.license}")

        track_dir = lib_root / "audio" / args.ucs_catid / args.id
        track_dir.mkdir(parents=True, exist_ok=True)
        rel_dir = f"audio/{args.ucs_catid}/{args.id}"
        moods = _split_csv(args.mood)
        instruments = _split_csv(args.instrument)
        tags = _split_csv(args.tag)
        uses = _split_csv(args.use)

        code, pre_qa = audio_qa.audit_media(
            src_audio,
            max_true_peak=-1.0,
            fail_on_silent=True,
            check_loop_seam=args.loopable,
            sheet=(track_dir / "qa" / "sheet.png") if (not args.skip_audit and shutil.which("ffmpeg")) else None,
        )
        if code == 2 and not args.skip_audit:
            return 2, pre_qa
        if code == 1 and not args.skip_audit:
            return 1, pre_qa

        pcm = pre_qa.get("pcm") or {}
        eb = pre_qa.get("ebur128") or {}
        probe = pre_qa.get("stream") or {}
        duration_s = probe.get("duration_s") or pcm.get("duration_s")
        if not duration_s or duration_s <= 0:
            raise ValueError("could not determine positive audio duration")
        loop_end_s = args.loop_end if args.loop_end is not None else (duration_s if args.loopable else None)

        meta = {
            "id": args.id,
            "ucs_catid": args.ucs_catid,
            "title": args.title,
            "genre": args.genre.lower(),
            "subgenre": args.subgenre.lower() if args.subgenre else None,
            "moods": moods,
            "instruments": instruments,
            "bpm": args.bpm,
            "key": args.key,
            "time_signature": args.time_signature,
            "duration_s": round(float(duration_s), 6),
            "loopable": bool(args.loopable),
            "loop_start_s": float(args.loop_start) if args.loopable else None,
            "loop_end_s": float(loop_end_s) if args.loopable else None,
            "files": {},
            "stems": {},
            "loudness_lufs": eb.get("integrated_lufs"),
            "true_peak_dbtp": eb.get("true_peak_dbtp"),
            "lra_lu": eb.get("lra_lu"),
            "generator_engine": args.engine,
            "generator_prompt_or_recipe": args.prompt_or_recipe,
            "license": args.license,
            "commercial_use_cleared": bool(args.commercial_cleared),
            "attribution": args.attribution,
            "created_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "sha256": "0" * 64,
            "tags": tags,
            "recommended_uses": uses,
        }

        if args.keep_wav or shutil.which("ffmpeg") is None:
            ext = src_audio.suffix.lower().lstrip(".")
            if ext not in FILE_KEYS:
                raise ValueError(f"unsupported audio extension .{ext}")
            master_dest = track_dir / f"{args.id}.{ext}"
            if src_audio != master_dest.resolve(strict=False):
                shutil.copyfile(src_audio, master_dest)
            meta["files"][ext] = f"{rel_dir}/{args.id}.{ext}"
        else:
            master_dest = track_dir / f"{args.id}.flac"
            _encode_flac(src_audio, master_dest, _build_vorbis_tags(meta))
            meta["files"]["flac"] = f"{rel_dir}/{args.id}.flac"
            if pre_qa.get("ebur128") is None:
                _, flac_qa = audio_qa.audit_media(master_dest, max_true_peak=-1.0, fail_on_silent=True)
                meta["loudness_lufs"] = (flac_qa.get("ebur128") or {}).get("integrated_lufs")
                meta["true_peak_dbtp"] = (flac_qa.get("ebur128") or {}).get("true_peak_dbtp")
                meta["lra_lu"] = (flac_qa.get("ebur128") or {}).get("lra_lu")

        if args.encode_delivery and shutil.which("ffmpeg") is not None:
            m4a_dest = track_dir / f"{args.id}.m4a"
            _encode_m4a(master_dest, m4a_dest)
            meta["files"]["m4a"] = f"{rel_dir}/{args.id}.m4a"

        for spec in args.stem or []:
            if "=" not in spec:
                raise ValueError(f"invalid --stem {spec!r}; use role=path")
            role, raw_path = spec.split("=", 1)
            role = role.strip().lower()
            if not SLUG_RE.match(role):
                raise ValueError(f"invalid stem role {role!r}")
            raw_stem = Path(raw_path).expanduser()
            audio_qa.ensure_not_symlink(raw_stem)
            stem_src = raw_stem.resolve(strict=True)
            if shutil.which("ffmpeg") is not None and not args.keep_wav:
                stem_dest = track_dir / "stems" / f"{role}.flac"
                _encode_flac(stem_src, stem_dest, [])
                meta["stems"][role] = f"{rel_dir}/stems/{role}.flac"
            else:
                stem_dest = track_dir / "stems" / f"{role}{stem_src.suffix.lower()}"
                stem_dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(stem_src, stem_dest)
                meta["stems"][role] = f"{rel_dir}/stems/{stem_dest.name}"

        if args.recipe is not None:
            raw_recipe = args.recipe.expanduser()
            audio_qa.ensure_not_symlink(raw_recipe)
            rsrc = raw_recipe.resolve(strict=True)
            rdest = track_dir / "recipe" / rsrc.name
            rdest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(rsrc, rdest)
            meta["generator_prompt_or_recipe"] = f"{rel_dir}/recipe/{rsrc.name}"

        meta["sha256"] = _sha256_file(master_dest)
        errs = validate_meta(meta, expected_id=args.id)
        if errs:
            raise ValueError("; ".join(errs))

        _atomic_write_text(track_dir / "qa" / "audit.json", json.dumps(pre_qa, indent=2) + "\n", stop_at=lib_root)
        body = (
            f"# {meta['title']}\n\n"
            f"- UCS ID: `{meta['id']}` ({meta['bpm']} BPM, {meta['key']}, {meta['time_signature']})\n"
            f"- Moods: {', '.join(meta['moods'])}\n"
            f"- Instruments: {', '.join(meta['instruments'])}\n"
            f"- Recommended uses: {', '.join(meta['recommended_uses'])}\n"
        )
        _atomic_write_text(card_path, dump_card(meta, body), stop_at=lib_root)
        cards = _load_cards(lib_root)
        _write_credits(lib_root, cards)
        return 0, {"status": "PASS", "id": meta["id"], "card": str(card_path), "master": str(master_dest), "sha256": meta["sha256"]}
    except (OSError, ValueError, RuntimeError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}


def cmd_export_clip(args: argparse.Namespace) -> tuple[int, dict]:
    lib_root = resolve_library(args.library)
    try:
        card_path = lib_root / "cards" / f"{args.id}.md"
        audio_qa.ensure_not_symlink(card_path, stop_at=lib_root)
        if not card_path.is_file():
            raise ValueError(f"track card not found: {card_path}")
        meta, _ = parse_card(card_path)
        errs = validate_meta(meta, expected_id=args.id)
        if errs:
            return 1, {"status": "FAIL", "failures": errs}
        if not meta["commercial_use_cleared"] and not args.allow_uncleared:
            raise ValueError(f"track {args.id} is not commercially cleared (pass --allow-uncleared for study)")

        if args.stem:
            if args.stem not in meta["stems"]:
                raise ValueError(f"stem {args.stem!r} not found in {args.id}")
            src_rel = meta["stems"][args.stem]
        else:
            src_rel = _primary_relpath(meta["files"])
        src_path = _safe_audio_relpath(lib_root, src_rel).resolve(strict=True)

        out_path = args.output.expanduser()
        audio_qa.ensure_not_symlink(out_path)
        if out_path.exists() and not args.force:
            raise ValueError(f"refusing to overwrite existing output without --force: {out_path}")
        if shutil.which("ffmpeg") is None:
            raise ValueError("ffmpeg is required for export-clip")

        out_path.parent.mkdir(parents=True, exist_ok=True)
        tmp_out = out_path.with_name(f".{out_path.stem}.tmp{out_path.suffix}")
        if tmp_out.exists():
            tmp_out.unlink()

        target_dur = args.duration if args.duration is not None else meta["duration_s"]
        loop_start = float(meta["loop_start_s"]) if meta.get("loopable") and meta.get("loop_start_s") is not None else 0.0
        loop_end = float(meta["loop_end_s"]) if meta.get("loopable") and meta.get("loop_end_s") is not None else float(meta["duration_s"])
        seg_dur = max(0.2, loop_end - loop_start)

        filters: list[str] = []
        inputs = ["-i", str(src_path)]
        if args.stem is None and target_dur > meta["duration_s"] + 0.005:
            if args.loop_crossfade > 0 and seg_dur > args.loop_crossfade * 2:
                step = seg_dur - args.loop_crossfade
                repeats = max(2, math.ceil((target_dur + args.loop_crossfade) / step))
                seg_filters = []
                for idx in range(repeats):
                    seg_filters.append(f"[0:a:0]atrim=start={loop_start:.6f}:end={loop_end:.6f},asetpts=PTS-STARTPTS[s{idx}]")
                cur = "s0"
                for idx in range(1, repeats):
                    nxt = f"m{idx}"
                    seg_filters.append(f"[{cur}][s{idx}]acrossfade=d={args.loop_crossfade:.4f}:c1=qsin:c2=qsin[{nxt}]")
                    cur = nxt
                filters.extend(seg_filters)
                chain_in = cur
            else:
                repeats = max(2, math.ceil(target_dur / meta["duration_s"]))
                filters.append(f"[0:a:0]aloop=loop={repeats - 1}:size=2147483647,asetpts=PTS-STARTPTS[looped]")
                chain_in = "looped"
            filters.append(f"[{chain_in}]atrim=start={args.start:.6f}:duration={target_dur:.6f},asetpts=PTS-STARTPTS[trimmed]")
        else:
            filters.append(f"[0:a:0]atrim=start={args.start:.6f}:duration={target_dur:.6f},asetpts=PTS-STARTPTS[trimmed]")

        post = ["trimmed"]
        ops: list[str] = []
        if args.duck_db is not None and args.duck_db != 0.0:
            ops.append(f"volume={args.duck_db:.2f}dB")
        if args.fade_in > 0:
            ops.append(f"afade=t=in:st=0:d={args.fade_in:.3f}")
        if args.fade_out > 0 and target_dur > args.fade_out:
            ops.append(f"afade=t=out:st={target_dur - args.fade_out:.3f}:d={args.fade_out:.3f}")
        ops.append("alimiter=limit=-1.2dB:attack=5:release=50")
        filters.append(f"[{post[0]}]{','.join(ops)}[out]")

        fmt = (args.format or out_path.suffix.lstrip(".") or "wav").lower()
        codec_args = {
            "wav": ["-c:a", "pcm_s24le", "-ar", "48000", "-ac", "2"],
            "flac": ["-c:a", "flac", "-sample_fmt", "s32", "-ar", "48000", "-ac", "2"],
            "m4a": ["-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-ac", "2"],
            "mp3": ["-c:a", "libmp3lame", "-b:a", "256k", "-ar", "48000", "-ac", "2"],
        }.get(fmt)
        if codec_args is None:
            raise ValueError(f"unsupported export format {fmt!r}")

        cmd = [
            "ffmpeg", "-v", "error", "-nostdin", "-protocol_whitelist", "file",
            *inputs, "-filter_complex", ";".join(filters), "-map", "[out]", *codec_args, "-y", str(tmp_out),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=180, check=False)
        if res.returncode != 0 or not tmp_out.is_file():
            if tmp_out.exists():
                tmp_out.unlink()
            raise RuntimeError(res.stderr[-400:].strip() or "ffmpeg export-clip failed")
        os.replace(tmp_out, out_path)

        ok_p, probe_info = audio_qa.run_ffprobe_info(out_path)
        return 0, {
            "status": "PASS",
            "id": meta["id"],
            "sha256": meta["sha256"],
            "license": meta["license"],
            "attribution": meta.get("attribution"),
            "output": str(out_path.resolve()),
            "duration_s": probe_info.get("duration_s") if ok_p else round(float(target_dur), 6),
        }
    except (OSError, ValueError, RuntimeError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}


def cmd_verify(args: argparse.Namespace) -> tuple[int, dict]:
    lib_root = resolve_library(args.library)
    failures: list[str] = []
    checked = 0
    try:
        audio_qa.ensure_not_symlink(lib_root)
        cards = _load_cards(lib_root)
        for path, m in cards:
            checked += 1
            for rel in [*m["files"].values(), *m["stems"].values()]:
                resolved = _safe_audio_relpath(lib_root, rel)
                if not resolved.is_file():
                    failures.append(f"{path.name}: missing audio asset {rel}")
            master_rel = _primary_relpath(m["files"])
            master_path = _safe_audio_relpath(lib_root, master_rel)
            if args.strict_hashes and master_path.is_file():
                digest = _sha256_file(master_path)
                if digest != m["sha256"]:
                    failures.append(f"{path.name}: sha256 mismatch (expected {m['sha256']}, got {digest})")
    except (OSError, ValueError) as exc:
        return 2, {"status": "UNAVAILABLE", "error": str(exc)}

    status = "FAIL" if failures else "PASS"
    return (1 if failures else 0), {"status": status, "library": str(lib_root), "checked_tracks": checked, "failures": failures}


def build_parser() -> argparse.ArgumentParser:
    """Create CLI parser for music-library operations."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--library", type=Path, default=None, help="Override $AUDIO_LIBRARY_DIR (default ~/AudioLibrary)")
    sub = parser.add_subparsers(dest="command", required=True)

    p_search = sub.add_parser("search", help="Search structured track card frontmatter")
    p_search.add_argument("--query", default=None)
    p_search.add_argument("--genre", default=None)
    p_search.add_argument("--subgenre", default=None)
    p_search.add_argument("--mood", action="append", default=[])
    p_search.add_argument("--instrument", action="append", default=[])
    p_search.add_argument("--tag", action="append", default=[])
    p_search.add_argument("--use", action="append", default=[])
    p_search.add_argument("--bpm-min", type=float, default=None)
    p_search.add_argument("--bpm-max", type=float, default=None)
    p_search.add_argument("--bpm-target", type=float, default=None)
    p_search.add_argument("--key", default=None)
    p_search.add_argument("--min-duration", type=float, default=None)
    p_search.add_argument("--max-duration", type=float, default=None)
    p_search.add_argument("--loopable", action="store_true")
    p_search.add_argument("--include-uncleared", action="store_true")
    p_search.add_argument("--limit", type=int, default=10)

    p_list = sub.add_parser("list", help="List library tracks")
    p_list.add_argument("--genre", default=None)
    p_list.add_argument("--cleared-only", action="store_true")
    p_list.add_argument("--loopable", action="store_true")

    p_audit = sub.add_parser("audit", help="Run PCM, EBU R128, silence, and loop-seam QA on an audio file")
    p_audit.add_argument("media", type=Path)
    p_audit.add_argument("--max-true-peak", type=float, default=-1.0)
    p_audit.add_argument("--min-lufs", type=float, default=None)
    p_audit.add_argument("--max-lufs", type=float, default=None)
    p_audit.add_argument("--max-lra", type=float, default=None)
    p_audit.add_argument("--max-dc-offset", type=float, default=0.02)
    p_audit.add_argument("--fail-on-silent", action="store_true")
    p_audit.add_argument("--fail-on-edge-pop", action="store_true")
    p_audit.add_argument("--check-silence", action="store_true")
    p_audit.add_argument("--check-loop-seam", action="store_true")
    p_audit.add_argument("--sheet", type=Path, default=None)

    p_reg = sub.add_parser("register", help="Tag, audit, and register a track card and lossless audio master")
    p_reg.add_argument("--id", required=True)
    p_reg.add_argument("--ucs-catid", required=True)
    p_reg.add_argument("--title", required=True)
    src_grp = p_reg.add_mutually_exclusive_group(required=True)
    src_grp.add_argument("--wav", type=Path)
    src_grp.add_argument("--flac", type=Path)
    p_reg.add_argument("--stem", action="append", default=[])
    p_reg.add_argument("--recipe", type=Path, default=None)
    p_reg.add_argument("--genre", required=True)
    p_reg.add_argument("--subgenre", default=None)
    p_reg.add_argument("--mood", action="append", required=True)
    p_reg.add_argument("--instrument", action="append", required=True)
    p_reg.add_argument("--tag", action="append", default=[])
    p_reg.add_argument("--use", action="append", required=True)
    p_reg.add_argument("--bpm", type=float, required=True)
    p_reg.add_argument("--key", required=True)
    p_reg.add_argument("--time-signature", default="4/4")
    p_reg.add_argument("--loopable", action="store_true")
    p_reg.add_argument("--loop-start", type=float, default=0.0)
    p_reg.add_argument("--loop-end", type=float, default=None)
    p_reg.add_argument("--engine", required=True)
    p_reg.add_argument("--prompt-or-recipe", required=True)
    p_reg.add_argument("--license", required=True, choices=sorted(ALLOWED_LICENSES))
    p_reg.add_argument("--commercial-cleared", action="store_true")
    p_reg.add_argument("--attribution", default=None)
    p_reg.add_argument("--encode-delivery", action="store_true")
    p_reg.add_argument("--keep-wav", action="store_true")
    p_reg.add_argument("--update", action="store_true")
    p_reg.add_argument("--skip-audit", action="store_true")

    p_exp = sub.add_parser("export-clip", help="Export a cleared, trimmed, or looped audio clip")
    p_exp.add_argument("id")
    p_exp.add_argument("--output", type=Path, required=True)
    p_exp.add_argument("--duration", type=float, default=None)
    p_exp.add_argument("--start", type=float, default=0.0)
    p_exp.add_argument("--loop-crossfade", type=float, default=0.0)
    p_exp.add_argument("--fade-in", type=float, default=0.0)
    p_exp.add_argument("--fade-out", type=float, default=0.0)
    p_exp.add_argument("--duck-db", type=float, default=None)
    p_exp.add_argument("--format", default=None)
    p_exp.add_argument("--stem", default=None)
    p_exp.add_argument("--allow-uncleared", action="store_true")
    p_exp.add_argument("--force", action="store_true")

    p_ver = sub.add_parser("verify", help="Verify all track cards, files, and SHA-256 digests")
    p_ver.add_argument("--strict-hashes", action="store_true")

    return parser


def main(argv: list[str] | None = None) -> int:
    """Dispatch portable music library commands."""
    args = build_parser().parse_args(argv)
    if args.command == "search":
        code, report = cmd_search(args)
    elif args.command == "list":
        code, report = cmd_list(args)
    elif args.command == "audit":
        code, report = audio_qa.audit_media(
            args.media,
            max_true_peak=args.max_true_peak,
            min_lufs=args.min_lufs,
            max_lufs=args.max_lufs,
            max_lra=args.max_lra,
            max_dc_offset=args.max_dc_offset,
            fail_on_silent=args.fail_on_silent,
            fail_on_edge_pop=args.fail_on_edge_pop,
            check_silence=args.check_silence,
            check_loop_seam=args.check_loop_seam,
            sheet=args.sheet,
        )
    elif args.command == "register":
        code, report = cmd_register(args)
    elif args.command == "export-clip":
        code, report = cmd_export_clip(args)
    elif args.command == "verify":
        code, report = cmd_verify(args)
    else:
        code, report = 2, {"status": "UNAVAILABLE", "error": f"unknown command {args.command}"}
    print(json.dumps(report, indent=2))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
