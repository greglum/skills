"""Guard the Codex chain count, whose miscount would pass silently as a wrong size."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parent / "context_inventory.py"


def git(repo: Path, *args: str) -> None:
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class CodexChainTest(unittest.TestCase):
    def test_chain_reads_the_ref_and_one_file_per_directory(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            git(repo, "init", "-q")
            (repo / "sub").mkdir()
            (repo / "AGENTS.md").write_text("r" * 100)
            (repo / "sub/AGENTS.override.md").write_text("o" * 40)
            (repo / "sub/AGENTS.md").write_text("a" * 900)  # shadowed by the override
            git(repo, "add", ".")
            git(repo, "-c", "user.name=t", "-c", "user.email=t", "commit", "-qm", "init")
            (repo / "AGENTS.md").write_text("r" * 50_000)  # uncommitted, must not count
            out = subprocess.run(
                [sys.executable, "-B", str(SCRIPT), "--repo", str(repo), "--ref", "HEAD", "--codex-max-bytes", "150"],
                check=True, capture_output=True, text=True,
            ).stdout
            chains = {c["dir"]: c for c in json.loads(out)["codex_chains"]}
            self.assertEqual(chains["sub"]["files"], ["AGENTS.md", "sub/AGENTS.override.md"])
            self.assertEqual(chains["sub"]["bytes"], 100 + 2 + 40)
            self.assertEqual(chains["sub"]["status"], "near")
            self.assertEqual(chains["."]["status"], "ok")


if __name__ == "__main__":
    unittest.main()
