"""Check scores.json and rebuild every file derived from it.

Run from the repository root: python3 docs/research/2026-11-20-skill-baseline/build_report.py
Writes scores.csv, scores-by-skill.md, fixes.md, fixes/<skill>.md and the metric table in
README.md (between the BEGIN/END markers). Exits 1 if any check fails, leaving files unchanged.
"""
import csv
import json
import re
import statistics as st
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
KEYS = ["trigger_precision", "boundary_clarity", "unique_value", "simplicity", "token_economy",
        "progressive_disclosure", "procedural_clarity", "calibrated_freedom", "completion_verification",
        "failure_handling", "safety_authority", "resource_integrity", "portability",
        "currency_consistency", "evaluation_readiness", "writing_clarity"]
ABBR = ["Trig", "Bound", "Value", "Simp", "Tok", "PD", "Proc", "Free", "Done", "Fail", "Safe", "Res",
        "Port", "Curr", "Eval", "Write"]
CITE = re.compile(r"((?:skills|docs|scripts)/[\w./-]+\.[\w]+|packs\.json|harnesses\.json|README\.md):(\d+)(?:-(\d+))?")
g = lambda x: f"{x:g}"


def line_count(rev: str, path: str, cache: dict) -> int | None:
    key = (rev, path)
    if key not in cache:
        p = subprocess.run(["git", "-C", str(ROOT), "show", f"{rev}:{path}"], capture_output=True, text=True)
        cache[key] = len(p.stdout.splitlines()) if p.returncode == 0 else None
    return cache[key]


def check(scores: list) -> tuple[list, dict]:
    problems, cache = [], {}
    stats = {"deductions": 0, "with_line_citation": 0, "citations": 0, "unresolved": 0}
    for r in scores:
        name, rev = r["skill"], r["scored_at"]
        missing = [k for k in KEYS if k not in r["metrics"]]
        if missing:
            problems.append(f"{name}: missing {missing}")
            continue
        for k in KEYS:
            m = r["metrics"][k]
            s, ded = m["score"], sum(d["points"] for d in m["deductions"])
            if not 1 <= s <= 10 or s * 2 != int(s * 2):
                problems.append(f"{name}.{k}: score {s} is not a half point from 1 to 10")
            if s > 3 and abs(10 - ded - s) > 0.01:
                problems.append(f"{name}.{k}: score {s} but deductions sum to {ded}")
            if s < 10 and not m["fix"].strip():
                problems.append(f"{name}.{k}: score {s} has no fix")
            for d in m["deductions"]:
                stats["deductions"] += 1
                found = CITE.findall(d["evidence"])
                stats["with_line_citation"] += bool(found)
                for path, a, b in found:
                    stats["citations"] += 1
                    n = line_count(rev, path, cache)
                    if n is None or int(a) > n or (b and int(b) > n):
                        stats["unresolved"] += 1
                        problems.append(f"{name}.{k}: {path}:{a} does not resolve at {rev}")
    return problems, stats


def main() -> int:
    scores = sorted(json.loads((HERE / "scores.json").read_text()), key=lambda r: r["skill"])
    expected = sorted(p.parent.name for p in (ROOT / "skills").glob("*/SKILL.md"))
    problems, stats = check(scores)
    names = [r["skill"] for r in scores]
    if names != expected:
        problems.append(f"skills differ from skills/: missing {sorted(set(expected) - set(names))}, "
                        f"extra {sorted(set(names) - set(expected))}")
    if problems:
        print("\n".join(problems))
        return 1

    rows = []
    for r in scores:
        sc = [r["metrics"][k]["score"] for k in KEYS]
        stale = r.get("stale_since", "").split(" ")[0]
        rows.append({"name": r["skill"], "sc": sc, "mean": st.mean(sc), "below": sum(x < 9.5 for x in sc),
                     "at": r["scored_at"], "stale": stale, "r": r})
    rows.sort(key=lambda x: (x["mean"], x["name"]))
    label = lambda x: f" (scored at {x['at']}" + (f", stale since {x['stale']})" if x["stale"] else ")") \
        if x["at"] != "2ee9068" or x["stale"] else ""

    with (HERE / "scores.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["skill", *KEYS, "mean", "min", "below_9_5", "scored_at", "stale_since"])
        for x in sorted(rows, key=lambda x: x["name"]):
            w.writerow([x["name"], *x["sc"], round(x["mean"], 2), min(x["sc"]), x["below"], x["at"], x["stale"]])

    table = ["# Scores by skill", "", "Part of the [skill quality baseline](README.md). Lowest mean first. "
             "Rows without a note were scored at `2ee9068`. Columns follow the rubric order:",
             ", ".join(f"{a} {k.replace('_', ' ')}" for a, k in zip(ABBR, KEYS)) + ".", "",
             "| Skill | " + " | ".join(ABBR) + " | Mean | <9.5 |", "|---|" + "---:|" * 18]
    for x in rows:
        table.append(f"| [`{x['name']}`](../../../skills/{x['name']}/SKILL.md){label(x)} | "
                     + " | ".join(g(v) for v in x["sc"]) + f" | {x['mean']:.2f} | {x['below']} |")
    (HERE / "scores-by-skill.md").write_text("\n".join(table) + "\n")

    fixes_dir = HERE / "fixes"
    fixes_dir.mkdir(exist_ok=True)
    for old in fixes_dir.glob("*.md"):
        old.unlink()
    index = ["# Fixes to reach 9.5", "", "One file per skill, lowest mean first. Each lists the metrics below 9.5, "
             "their scores and the scorer's proposed fixes, generated from [`scores.json`](scores.json). "
             "Verify a fix against the cited source before applying it.", ""]
    for x in rows:
        meta = f"mean {x['mean']:.2f}, scored at {x['at']}" + (f", stale since {x['stale']}" if x["stale"] else "")
        body = [f"# Fixes for {x['name']}", "", f"{meta[0].upper()}{meta[1:]}. Back to the [index](../fixes.md).", ""]
        for k in KEYS:
            m = x["r"]["metrics"][k]
            if m["score"] < 9.5:
                body.append(f"- **{k}** {g(m['score'])}: {m['fix'].strip()}")
        (fixes_dir / f"{x['name']}.md").write_text("\n".join(body) + "\n")
        index.append(f"- [{x['name']}](fixes/{x['name']}.md): {meta}")
    (HERE / "fixes.md").write_text("\n".join(index) + "\n")

    mt = ["| Metric | Mean | Min | Max | Skills at 9.5+ |", "|---|---:|---:|---:|---:|"]
    for i, k in enumerate(KEYS):
        v = [x["sc"][i] for x in rows]
        mt.append(f"| {ABBR[i]}: {k.replace('_', ' ')} | {st.mean(v):.2f} | {g(min(v))} | {g(max(v))} | "
                  f"{sum(s >= 9.5 for s in v)} of {len(v)} |")
    readme = (HERE / "README.md").read_text()
    readme, n = re.subn(r"(<!-- BEGIN metric table -->\n).*?(\n<!-- END metric table -->)",
                        lambda m: m.group(1) + "\n".join(mt) + m.group(2), readme, flags=re.S)
    if n != 1:
        print("README.md metric table markers not found")
        return 1
    (HERE / "README.md").write_text(readme)

    cells = [v for x in rows for v in x["sc"]]
    short = [(i, 9.5 - v) for x in rows for i, v in enumerate(x["sc"]) if v < 9.5]
    below = sorted(x["below"] for x in rows)
    print(f"{len(rows)} skills, {len(cells)} scores, mean {st.mean(cells):.2f}, "
          f"{sum(v < 9.5 for v in cells)} below 9.5, per-skill below 9.5 from {below[0]} to {below[-1]} "
          f"(median {st.median(below):g})")
    gap = sum(p for i, p in short if KEYS[i] in ("boundary_clarity", "evaluation_readiness"))
    print(f"points short of 9.5: {sum(p for _, p in short):g}, boundary plus evaluation {gap:g}")
    print(f"deductions {stats['deductions']}, with a path:line citation {stats['with_line_citation']}, "
          f"citations {stats['citations']}, unresolved {stats['unresolved']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
