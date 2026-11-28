"""Ledger state tracking and offline HTML reporting for Rust migrations."""

from __future__ import annotations

import html
import json
from typing import Any


def render_html(sm: dict, max_i: int) -> str:
    """Render an offline, self-contained HTML migration summary."""
    e = lambda s: html.escape(str(s), quote=True)
    rw = lambda vs: "<tr>" + "".join(f"<td>{e(v)}</td>" for v in vs) + "</tr>"
    sr = "".join(
        rw([p, s["files_scanned"], s["non_blank_loc"], s["forbid_unsafe_code"]])
        for p in ("before", "after")
        if (s := sm["scans"].get(p))
    )
    br = "".join(
        rw([
            b["stage"],
            f"{b['wall_time_ms']:.1f}ms",
            f"{b['speedup_vs_legacy']:.2f}x" if b.get("speedup_vs_legacy") is not None else "n/a",
            b.get("notes", ""),
        ])
        for b in sm["benchmarks"]
    )
    ir = "".join(
        rw([k, f"{i['iteration']}/{max_i}", i["passed"], i["failed"], i.get("summary", ""), i.get("fix", "")])
        for k in ("test", "parity")
        for i in sm["iterations"][k]
    )
    wn = "".join(f"<li>{e(w)}</li>" for w in sm["warnings"])
    return (
        f'<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>{e(sm["project"])}</title>'
        "<style>body{font:14px sans-serif;max-width:860px;margin:2rem auto}table{width:100%;border-collapse:collapse}td{border:1px solid #ccc;padding:4px}</style></head>"
        f'<body><h1>{e(sm["project"])}</h1><p>{e(sm["legacy_language"])}</p><table>{sr}</table><table>{br}</table><table>{ir}</table>'
        + (f"<ul>{wn}</ul>" if wn else "") + "</body></html>\n"
    )


def run_ledger(a: Any, mc: Any) -> tuple[dict, int]:
    """Execute ledger init, scan/benchmark/iteration updates, or summary export."""
    act = a.ledger_cmd
    if act == "init":
        mc._ws(
            mc._vp(a.out, "out", "ledger"),
            json.dumps(
                {
                    "schema_version": 1,
                    "created_at": mc._now(),
                    "project": a.project,
                    "legacy_language": a.legacy_lang,
                    "max_iterations": mc.MAX_I,
                    "scans": {},
                    "benchmarks": [],
                    "iterations": {"test": [], "parity": []},
                    "warnings": [],
                },
                indent=2,
            ) + "\n",
        )
        return {"status": "initialized", "project": a.project, "legacy_language": a.legacy_lang}, 0
    path = mc._vp(a.ledger, "file", "ledger")
    led = mc._rj(path, "ledger")
    if not all(k in led for k in ("project", "legacy_language", "scans", "benchmarks", "iterations", "warnings")):
        raise mc.UsageError("bad ledger")
    save = lambda: mc._ws(path, json.dumps(led, indent=2) + "\n")
    if act == "record-scan":
        if (a.scan_json is None) == (a.dir is None):
            raise mc.UsageError("need --scan-json or --dir")
        if a.max_loc < 1:
            raise mc.UsageError("bad --max-loc")
        sc = (
            mc._rj(mc._vp(a.scan_json, "file", "scan"), "scan")
            if a.scan_json is not None
            else mc.scan_directory(mc._vp(a.dir, "dir", "directory"), a.phase, a.max_loc, False)
        )
        if not all(k in sc for k in ("files_scanned", "non_blank_loc", "forbid_unsafe_code")):
            raise mc.UsageError("bad scan")
        led["scans"][a.phase] = sc
        save()
        return {"status": "recorded", "phase": a.phase, "files_scanned": sc.get("files_scanned")}, 0
    if act == "record-benchmark":
        mc._fin(a.wall_time_ms, True, "wall-time-ms")
        if a.peak_rss_mb is not None:
            mc._fin(a.peak_rss_mb, False, "peak-rss-mb")
        ent = {
            "stage": a.stage,
            "label": a.label or a.stage,
            "wall_time_ms": a.wall_time_ms,
            "peak_rss_mb": a.peak_rss_mb,
            "notes": a.notes or "",
            "recorded_at": mc._now(),
        }
        led["benchmarks"] = [b for b in led["benchmarks"] if b["stage"] != a.stage] + [ent]
        save()
        return {"status": "recorded", "stage": a.stage, "wall_time_ms": a.wall_time_ms}, 0
    if act == "record-iteration":
        if a.iteration < 1 or a.passed < 0 or a.failed < 0:
            raise mc.UsageError("bad counts")
        if a.max_abs_error is not None:
            mc._fin(a.max_abs_error, False, "max-abs-error")
        if a.iteration > mc.MAX_I or len(led["iterations"][a.kind]) >= mc.MAX_I:
            msg = f"{a.kind} iter {a.iteration} exceeds max-{mc.MAX_I}"
            led["warnings"].append(msg)
            save()
            return {
                "status": "budget_exceeded",
                "kind": a.kind,
                "iteration": a.iteration,
                "max_iterations": mc.MAX_I,
                "budget_exceeded": True,
                "warning": msg,
            }, 1
        exh = a.iteration == mc.MAX_I and a.failed > 0
        led["iterations"][a.kind].append({
            "iteration": a.iteration,
            "total": a.total if a.total is not None else a.passed + a.failed,
            "passed": a.passed,
            "failed": a.failed,
            "clippy_warnings": a.clippy_warnings,
            "max_abs_error": a.max_abs_error,
            "summary": a.summary or "",
            "fix": a.fix or "",
            "recorded_at": mc._now(),
        })
        warn = f"{a.kind} budget {mc.MAX_I} exhausted ({a.failed} failed)" if exh else ""
        if warn:
            led["warnings"].append(warn)
        save()
        return {
            "status": "budget_exhausted" if exh else "recorded",
            "kind": a.kind,
            "iteration": a.iteration,
            "max_iterations": mc.MAX_I,
            "budget_remaining": mc.MAX_I - a.iteration,
            "budget_exhausted": exh,
            "budget_exceeded": False,
            "warning": warn,
        }, 0
    leg = next(
        (b["wall_time_ms"] for b in led["benchmarks"] if b["stage"] == "legacy_baseline" and b["wall_time_ms"] > 0),
        None,
    )
    benches = [
        {**b, "speedup_vs_legacy": round(leg / b["wall_time_ms"], 4) if leg and b["wall_time_ms"] > 0 else None}
        for b in sorted(led["benchmarks"], key=lambda x: mc.STAGES.index(x["stage"]) if x["stage"] in mc.STAGES else 99)
    ]
    sm = {
        "project": led["project"],
        "legacy_language": led["legacy_language"],
        "generated_at": mc._now(),
        "max_iterations_budget": mc.MAX_I,
        "scans": led["scans"],
        "benchmarks": benches,
        "iterations": led["iterations"],
        "warnings": led["warnings"],
    }
    if a.html is not None:
        mc._ws(mc._vp(a.html, "out", "html"), render_html(sm, mc.MAX_I))
        sm["html_written"] = True
    return sm, 0
