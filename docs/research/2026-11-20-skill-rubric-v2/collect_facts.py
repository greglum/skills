#!/usr/bin/env python3
"""Collect deterministic facts for every skill using the repository's own checkers."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import unquote

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO / "scripts"))
sys.path.insert(0, str(REPO / "skills/harden-skill/scripts"))

import check as repo_check  # noqa: E402
import inspect_skill  # noqa: E402
import test_shared_copies  # noqa: E402

OUT_PATH = Path(__file__).resolve().parent / "facts.json"


def git_rev_parse(ref: str) -> str:
    return subprocess.check_output(["git", "-C", str(REPO), "rev-parse", ref], text=True).strip()


def catalog_rows(repo: Path) -> dict[str, dict[str, object]]:
    rows: dict[str, dict[str, object]] = {}
    cat = repo / "docs/catalog.md"
    if not cat.is_file():
        return rows
    for line_no, line in enumerate(cat.read_text().splitlines(), 1):
        m = re.match(r"^\|\s*\[`?([^`\]]+)`?\]\(\.\./skills/([^/)]+)/SKILL\.md\)\s*\|\s*(.*?)\s*\|\s*(.*?)\s*\|$", line)
        if m:
            rows[m.group(2)] = {
                "line": line_no,
                "label": m.group(1),
                "summary": m.group(3),
                "runs": m.group(4),
            }
    return rows


def file_mentions(path: Path, skills: list[str]) -> dict[str, list[int]]:
    found: dict[str, list[int]] = {s: [] for s in skills}
    if not path.is_file():
        return found
    for line_no, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
        for s in skills:
            if f"skills/{s}/" in line or f"`{s}`" in line or f"[{s}]" in line:
                found[s].append(line_no)
    return found


def ref_chain_depth(skill_dir: Path) -> int:
    """Measure max link hop depth from SKILL.md across local markdown files."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return 0
    seen = {skill_md.resolve(): 0}
    queue = [skill_md.resolve()]
    max_depth = 0
    while queue:
        cur = queue.pop(0)
        depth = seen[cur]
        max_depth = max(max_depth, depth)
        text = cur.read_text(errors="replace")
        for raw in inspect_skill.LINK_RE.findall(text):
            target, _, _ = unquote(inspect_skill.link_target(raw)).partition("#")
            if not target or re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("~"):
                continue
            nxt = (cur.parent / target).resolve()
            if nxt.is_file() and nxt.suffix == ".md" and nxt.is_relative_to(skill_dir.resolve()) and nxt not in seen:
                seen[nxt] = depth + 1
                queue.append(nxt)
    return max_depth


def shared_copy_index() -> dict[str, dict[str, str]]:
    out: dict[str, dict[str, str]] = {}
    for (owner, pattern), rels in test_shared_copies.SHARED.items():
        for rel in rels:
            out.setdefault(owner, {})[rel] = f"canonical_for:{pattern}"
            for bundle in sorted((REPO / "skills").glob(pattern)):
                if bundle.name != owner and (bundle / rel).exists():
                    out.setdefault(bundle.name, {})[rel] = f"copy_of:{owner}"
    return out


def collect() -> dict[str, object]:
    skills_root = REPO / "skills"
    skill_dirs = sorted(p for p in skills_root.iterdir() if p.is_dir() and not repo_check.only_leftovers(p))
    skill_names = [p.name for p in skill_dirs]

    packs_data = json.loads((REPO / "packs.json").read_text()) if (REPO / "packs.json").is_file() else {}
    packs_map: dict[str, list[str]] = packs_data.get("packs", {})
    companions_map: dict[str, list[str]] = packs_data.get("companions", {})
    codex_only = set(json.loads((REPO / "harnesses.json").read_text()).get("codex_only", []))
    cat = catalog_rows(REPO)
    wf_mentions = file_mentions(REPO / "docs/workflows.md", skill_names)
    ver_mentions = file_mentions(REPO / "docs/verification.md", skill_names)
    shared = shared_copy_index()

    companion_of: dict[str, list[str]] = {s: [] for s in skill_names}
    for parent, deps in companions_map.items():
        for d in deps:
            if d in companion_of:
                companion_of[d].append(parent)

    records: dict[str, dict[str, object]] = {}
    for skill_dir in skill_dirs:
        name = skill_dir.name
        md_path = skill_dir / "SKILL.md"
        text = md_path.read_text(encoding="utf-8", errors="replace")
        fields = repo_check.frontmatter(text) or {}
        fm = {k: f.value for k, f in fields.items()}
        fm_lines = {k: f.line for k, f in fields.items()}

        desc = fm.get("description", "")
        claude_explicit = fm.get("disable-model-invocation", "").lower() == "true"
        policy_path = skill_dir / "agents/openai.yaml"
        policy_findings: list[inspect_skill.Finding] = []
        codex_implicit = inspect_skill.openai_policy(policy_path, policy_findings, required=claude_explicit)
        is_explicit = claude_explicit or (codex_implicit is False)
        budget = repo_check.EXPLICIT_BUDGET if claude_explicit else repo_check.AUTO_BUDGET

        insp = inspect_skill.inspect(skill_dir, profile="auto")
        # Make finding paths repo-relative
        for item in insp["findings"]:
            p = Path(str(item["path"]))
            if p.is_relative_to(REPO):
                item["path"] = str(p.relative_to(REPO))

        check_errors = [
            e.replace(str(REPO) + "/", "")
            for e in repo_check.check_skill(skill_dir)
        ]

        all_files = sorted(
            f for f in skill_dir.rglob("*")
            if f.is_file() and "__pycache__" not in f.parts and f.name != ".DS_Store"
        )
        rel_files = [str(f.relative_to(skill_dir)) for f in all_files]
        refs = [r for r in rel_files if r.startswith("references/")]
        scripts = [r for r in rel_files if r.startswith("scripts/")]
        tests = [r for r in scripts if Path(r).name.startswith("test_") or (Path(r).name.startswith("test") and r.endswith(".mjs"))]
        assets = [r for r in rel_files if r.startswith("assets/")]
        oversized = [
            {"file": str(f.relative_to(REPO)), "bytes": f.stat().st_size}
            for f in all_files
            if f.suffix in {".md", ".py", ".mjs", ".js", ".sh", ".yaml", ".yml", ".txt"} and f.stat().st_size > 20000
        ]

        em_dashes = []
        for f in all_files:
            if f.suffix == ".md":
                fenced = False
                for n, line in enumerate(f.read_text(errors="replace").splitlines(), 1):
                    if line.lstrip().startswith(("```", "~~~")):
                        fenced = not fenced
                    elif not fenced and repo_check.EM_DASH in line:
                        em_dashes.append(f"{f.relative_to(REPO)}:{n}")

        # Check unlinked markdown files inside bundle
        linked_targets = set()
        for f in all_files:
            if f.suffix == ".md":
                for raw in inspect_skill.LINK_RE.findall(f.read_text(errors="replace")):
                    tgt, _, _ = unquote(inspect_skill.link_target(raw)).partition("#")
                    if tgt and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", tgt):
                        resolved = (f.parent / tgt).resolve()
                        if resolved.is_relative_to(skill_dir.resolve()):
                            linked_targets.add(str(resolved.relative_to(skill_dir.resolve())))
        unlinked_docs = [
            r for r in rel_files
            if r.endswith(".md") and r not in {"SKILL.md", "SOURCE.md", "LICENSE"} and r not in linked_targets
        ]

        records[name] = {
            "name": name,
            "sha": git_rev_parse("HEAD"),
            "frontmatter_fields": sorted(fm.keys()),
            "frontmatter_lines": fm_lines,
            "description": desc,
            "description_len": len(desc),
            "description_budget": budget,
            "budget_remaining": budget - len(desc),
            "over_budget": len(desc) > budget,
            "compatibility": fm.get("compatibility", ""),
            "compatibility_len": len(fm.get("compatibility", "")),
            "allowed_tools": fm.get("allowed-tools", ""),
            "invocation": {
                "claude_disable_model_invocation": claude_explicit,
                "codex_allow_implicit_invocation": codex_implicit,
                "has_openai_yaml": policy_path.is_file(),
                "is_explicit_only": is_explicit,
                "invocation_aligned": (claude_explicit and codex_implicit is False) or (not claude_explicit and codex_implicit is not False),
                "codex_only": name in codex_only,
                "catalog_runs": cat.get(name, {}).get("runs"),
            },
            "packs": sorted(p for p, members in packs_map.items() if name in members),
            "companions": companions_map.get(name, []),
            "companion_of": sorted(companion_of.get(name, [])),
            "catalog_row": cat.get(name),
            "workflows_lines": wf_mentions.get(name, []),
            "verification_lines": ver_mentions.get(name, []),
            "size": {
                "skill_md_lines": len(text.splitlines()),
                "skill_md_bytes": md_path.stat().st_size,
                "skill_md_est_tokens": (md_path.stat().st_size + 3) // 4,
                "bundle_file_count": len(all_files),
                "bundle_total_bytes": sum(f.stat().st_size for f in all_files),
                "references_files": refs,
                "scripts_files": scripts,
                "test_files": tests,
                "assets_files": assets,
                "oversized_files": oversized,
            },
            "links": {
                "max_ref_depth": ref_chain_depth(skill_dir),
                "unlinked_docs": unlinked_docs,
            },
            "em_dash_hits": em_dashes,
            "check_py_errors": check_errors,
            "inspector_summary": insp["summary"],
            "inspector_findings": insp["findings"],
            "shared_copy_role": shared.get(name, {}),
        }

    return {
        "schema_version": 1,
        "origin_main_sha": git_rev_parse("origin/main"),
        "head_sha": git_rev_parse("HEAD"),
        "skill_count": len(skill_names),
        "skills": records,
    }


def main() -> int:
    data = collect()
    OUT_PATH.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"Wrote {data['skill_count']} skills to {OUT_PATH.relative_to(REPO)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
