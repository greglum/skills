"""Keep files that several bundles carry identical to their canonical source.

Each bundle must install alone, so shared scripts and references are copied rather than linked.
Any bundle that carries a file with a canonical name must match the canonical copy byte for byte.
"""

import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"

# canonical bundle -> files other bundles may carry; candidates are the bundles matching the glob
SHARED = {
    ("retro-guardrails", "retro-*"): (
        "scripts/collect_history.py",
        "scripts/git_evidence.py",
        "scripts/github_evidence.py",
        "scripts/repo_controls.py",
        "scripts/retro_state.py",
        "references/ledger.md",
    ),
    ("analyze-agent-history", "retro-*"): ("scripts/session_records.py",),
}


class SharedCopies(unittest.TestCase):
    def test_copies_match_their_canonical_source(self):
        for (owner, pattern), files in SHARED.items():
            for relative in files:
                canonical = SKILLS / owner / relative
                self.assertTrue(canonical.is_file(), f"canonical {owner}/{relative} is missing")
                copies = [
                    bundle / relative
                    for bundle in sorted(SKILLS.glob(pattern))
                    if bundle.name != owner and (bundle / relative).exists()
                ]
                self.assertTrue(copies, f"no bundle carries a copy of {owner}/{relative}; remove the entry")
                for copy in copies:
                    with self.subTest(copy=str(copy.relative_to(SKILLS))):
                        self.assertEqual(
                            copy.read_bytes(),
                            canonical.read_bytes(),
                            f"{copy.relative_to(SKILLS)} differs from {owner}/{relative}; "
                            f"copy the canonical file over it",
                        )


if __name__ == "__main__":
    unittest.main()
