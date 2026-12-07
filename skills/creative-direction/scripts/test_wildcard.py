"""Unit tests for creative-direction wildcard sampler."""

from __future__ import annotations

import json
import random
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import wildcard


class WildcardSamplerTests(unittest.TestCase):
    def test_seed_determinism_text_and_json(self):
        first = subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPTS / "wildcard.py"), "--count", "4", "--seed", "20261127", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        second = subprocess.run(
            [sys.executable, "-B", "-I", str(SCRIPTS / "wildcard.py"), "--count", "4", "--seed", "20261127", "--json"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertEqual(first.stdout, second.stdout)
        payload = json.loads(first.stdout)
        self.assertEqual(payload["seed"], 20261127)
        self.assertEqual(len(payload["cards"]), 4)

    def test_cluster_and_facet_uniqueness_across_fifty_seeds(self):
        facets = list(wildcard.FACET_ORDER)
        for seed in range(1000, 1050):
            with self.subTest(seed=seed):
                cards = wildcard.draw(8, facets, random.Random(seed))
                clusters = [c["cluster"] for c in cards]
                self.assertEqual(len(clusters), len(set(clusters)))
                for facet in facets:
                    vals = [c[facet] for c in cards]
                    self.assertEqual(len(vals), len(set(vals)), msg=f"duplicate {facet}")

    def test_exclude_clusters_removes_excluded_and_caps_capacity(self):
        excluded = ["deep-nature", "built", "craft"]
        for seed in range(20):
            cards = wildcard.draw(7, ["domain", "strategy"], random.Random(seed), exclude_clusters=excluded)
            for card in cards:
                self.assertNotIn(card["cluster"], excluded)
        with self.assertRaises(ValueError):
            wildcard.draw(8, ["domain", "strategy"], random.Random(0), exclude_clusters=excluded)

    def test_cli_rejects_count_over_capacity_after_cluster_exclusions(self):
        with tempfile.TemporaryDirectory() as cwd:
            result = subprocess.run(
                [sys.executable, "-B", "-I", str(SCRIPTS / "wildcard.py"), "--count", "8",
                 "--facets", "domain,strategy", "--exclude-clusters", "deep-nature,built,craft", "--json"],
                cwd=cwd, capture_output=True, text=True,
            )
        self.assertEqual(result.returncode, 2, result.stdout + result.stderr)
        self.assertIn("count 8 exceeds available values for facet 'domain' (7)", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_invalid_inputs_raise_or_exit_nonzero(self):
        for bad_count in (0, 11):
            proc = subprocess.run(
                [sys.executable, "-B", str(SCRIPTS / "wildcard.py"), "--count", str(bad_count)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 2)

        unknown_facet = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "wildcard.py"), "--facets", "bogus"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(unknown_facet.returncode, 2)

        unknown_cluster = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "wildcard.py"), "--exclude-clusters", "missing-cluster"],
            capture_output=True,
            text=True,
            check=False,
        )
        self.assertEqual(unknown_cluster.returncode, 2)

    def test_list_reports_clusters_and_facets(self):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPTS / "wildcard.py"), "--list"],
            capture_output=True,
            text=True,
            check=True,
        )
        self.assertIn("clusters:", proc.stdout)
        self.assertIn("strategy", proc.stdout)


if __name__ == "__main__":
    unittest.main()
