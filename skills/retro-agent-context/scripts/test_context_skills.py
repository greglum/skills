#!/usr/bin/env python3
"""Tests for repository skill links and Antigravity code-block/inline include ignoring."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().with_name("context_inventory.py")
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "t",
    "GIT_AUTHOR_EMAIL": "t@localhost",
    "GIT_COMMITTER_NAME": "t",
    "GIT_COMMITTER_EMAIL": "t@localhost",
}


class ContextSkillLinkTests(unittest.TestCase):
    def test_committed_dangling_and_valid_skill_links(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td).resolve() / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True, env=GIT_ENV)
            (repo / "docs").mkdir()
            (repo / "docs/shared.md").write_text("Shared.\n", encoding="utf-8")
            (repo / ".agents/skills/real/references").mkdir(parents=True)
            (repo / ".agents/skills/real/SKILL.md").write_text("---\nname: real\ndescription: Real.\n---\nBody.\n")
            (repo / ".agents/skills/real/references/shared.md").symlink_to("../../../../docs/shared.md")
            (repo / ".claude").mkdir()
            (repo / ".claude/skills").symlink_to("../.agents/skills")
            (repo / ".gemini").mkdir()
            (repo / ".gemini/skills").symlink_to("../nowhere")
            (repo / ".agents/skills/dead_md").mkdir(parents=True)
            (repo / ".agents/skills/dead_md/SKILL.md").symlink_to("missing.md")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True, env=GIT_ENV)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True, env=GIT_ENV)

            proc = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--repo", str(repo), "--ref", "HEAD"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            sk = json.loads(proc.stdout)["skills"]
            self.assertEqual([m["path"] for m in sk["mirrors"]], [".claude/skills"])
            self.assertEqual(sk["broken_links"], [".agents/skills/dead_md/SKILL.md", ".gemini/skills"])

    def test_antigravity_skips_fenced_and_inline_code_includes(self) -> None:
        with tempfile.TemporaryDirectory() as td:
            repo = Path(td).resolve() / "repo"
            repo.mkdir()
            subprocess.run(["git", "-C", str(repo), "init", "-q", "-b", "main"], check=True, env=GIT_ENV)
            (repo / "big.md").write_text("x" * 25_000, encoding="utf-8")
            (repo / "AGENTS.md").write_text("```\n@[f](big.md)\n```\nInline `@[c](big.md)`.\n", encoding="utf-8")
            subprocess.run(["git", "-C", str(repo), "add", "."], check=True, env=GIT_ENV)
            subprocess.run(["git", "-C", str(repo), "commit", "-qm", "init"], check=True, env=GIT_ENV)

            proc = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--repo", str(repo), "--ref", "HEAD"],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            agy = json.loads(proc.stdout)["antigravity_rules"]
            self.assertEqual(agy["over_byte_cap"], [])
            self.assertEqual(agy["files"][0]["includes_expanded"], 0)


if __name__ == "__main__":
    unittest.main()
