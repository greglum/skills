import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location(
    "check_upstream_watchlist",
    Path(__file__).with_name("check_upstream_watchlist.py"),
)
module = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(module)


def sample_watchlist() -> dict:
    return {
        "schema_version": 1,
        "updated_at": "2026-11-27",
        "description": "Fixture watchlist.",
        "ignored_repos": ["FFmpeg/FFmpeg"],
        "repos": [
            {
                "repo": "google/skills",
                "tier": 1,
                "category": "official-vendor",
                "license": "Apache-2.0",
                "rights_mode": "original-synthesis",
                "last_reviewed_sha": "e3c591afe426",
                "last_reviewed_date": "2026-11-14",
                "last_observed_sha": "10c799ee69bc",
                "last_observed_date": "2026-11-27",
                "notes": "Google skills.",
            },
            {
                "repo": "cursor/plugins",
                "tier": 1,
                "category": "engineering",
                "license": "MIT",
                "rights_mode": "original-synthesis",
                "subpath": "pstack",
                "last_reviewed_sha": "6b0300214a09",
                "last_reviewed_date": "2026-11-06",
                "last_observed_sha": "9e278fe4d4ec",
                "last_observed_date": "2026-11-27",
                "notes": "Lauren Tan pstack.",
            },
            {
                "repo": "trailofbits/skills",
                "tier": 1,
                "category": "security",
                "license": "CC-BY-SA-4.0",
                "rights_mode": "ideas-only",
                "last_reviewed_sha": "149d7b21f406",
                "last_reviewed_date": "2026-11-12",
                "last_observed_sha": "149d7b21f406",
                "last_observed_date": "2026-11-27",
                "notes": "Ideas only.",
            },
        ],
    }


class WatchlistValidationTests(unittest.TestCase):
    def test_real_watchlist_is_valid_and_has_core_repos(self):
        combined, files = module.load_watchlist_bundle(module.DEFAULT_WATCHLIST)
        self.assertEqual(module.validate_bundle(files), [])
        self.assertEqual(len(files), 2)
        self.assertEqual(len(combined["repos"]), 76)
        for file_path, _ in files:
            self.assertLess(file_path.stat().st_size, 16000)
        names = {r["repo"] for r in combined["repos"]}
        for expected in ("google/skills", "mattpocock/skills", "cursor/plugins", "emilkowalski/skills", "google-gemini/demolab"):
            self.assertIn(expected, names)

    def test_include_loading_and_cross_file_duplicate_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            main_path = root / "upstream-watchlist.json"
            inc_path = root / "tier3.json"
            root_data = sample_watchlist()
            root_data["include"] = ["tier3.json"]
            inc_data = {
                "schema_version": 1,
                "updated_at": "2026-11-27",
                "description": "Tier 3.",
                "repos": [
                    {
                        "repo": "ibelick/ui-skills",
                        "tier": 3,
                        "category": "ui-motion",
                        "license": "MIT",
                        "rights_mode": "original-synthesis",
                        "last_reviewed_sha": None,
                        "last_reviewed_date": None,
                        "last_observed_sha": "49289efa4ce2",
                        "last_observed_date": "2026-11-27",
                        "notes": "UI craft.",
                    }
                ],
            }
            main_path.write_text(module.format_watchlist_json(root_data), encoding="utf-8")
            inc_path.write_text(module.format_watchlist_json(inc_data), encoding="utf-8")
            combined, files = module.load_watchlist_bundle(main_path)
            self.assertEqual(module.validate_bundle(files), [])
            self.assertEqual(len(combined["repos"]), 4)

            dup_data = copy.deepcopy(inc_data)
            dup_data["repos"][0]["repo"] = "Google/Skills"
            inc_path.write_text(module.format_watchlist_json(dup_data), encoding="utf-8")
            _, dup_files = module.load_watchlist_bundle(main_path)
            errs = module.validate_bundle(dup_files)
            self.assertTrue(any("duplicate repo across files" in e for e in errs))

            bad_root = copy.deepcopy(root_data)
            bad_root["include"] = ["../escape.json"]
            main_path.write_text(json.dumps(bad_root), encoding="utf-8")
            with self.assertRaises(ValueError):
                module.load_watchlist_bundle(main_path)

            bad_root["include"] = ["/etc/passwd"]
            main_path.write_text(json.dumps(bad_root), encoding="utf-8")
            with self.assertRaises(ValueError):
                module.load_watchlist_bundle(main_path)

    def test_rejects_duplicate_case_insensitive_repo(self):
        data = sample_watchlist()
        dup = copy.deepcopy(data["repos"][0])
        dup["repo"] = "Google/Skills"
        data["repos"].append(dup)
        errors = module.validate_watchlist(data)
        self.assertTrue(any("duplicate" in e for e in errors))

    def test_rejects_bad_tier_and_invalid_sha(self):
        data = sample_watchlist()
        data["repos"][0]["tier"] = 9
        data["repos"][0]["last_reviewed_sha"] = "NOTHEX"
        errors = module.validate_watchlist(data)
        self.assertTrue(any("tier" in e for e in errors))
        self.assertTrue(any("last_reviewed_sha" in e for e in errors))

    def test_rejects_machine_paths(self):
        data = sample_watchlist()
        data["repos"][0]["notes"] = "Check " + "/" + "Users/alice/skills"
        errors = module.validate_watchlist(data)
        self.assertTrue(any("machine-specific path" in e for e in errors))

    def test_rejects_non_ideas_only_for_restricted_licenses(self):
        for lic in ("CC-BY-SA-4.0", "NOASSERTION", "NONE"):
            data = sample_watchlist()
            data["repos"][2]["license"] = lic
            data["repos"][2]["rights_mode"] = "original-synthesis"
            errors = module.validate_watchlist(data)
            self.assertTrue(any("ideas-only" in e for e in errors), lic)


class DriftAndDiscoveryTests(unittest.TestCase):
    def test_classify_repo_variants(self):
        entry = sample_watchlist()["repos"][0]
        changed = module.classify_repo(
            entry,
            {"sha": "10c799ee69bc", "date": "2026-11-27T22:21:56Z", "license": "Apache-2.0", "headline": "Update"},
            None,
        )
        self.assertEqual(changed["status"], "changed")
        self.assertFalse(changed["license_changed"])
        self.assertIn("/compare/e3c591afe426...10c799ee69bc", changed["compare_url"])

        unchanged = module.classify_repo(
            entry,
            {"sha": "e3c591afe426", "date": "2026-11-14T15:30:00Z", "license": "MIT", "headline": "Same"},
            None,
        )
        self.assertEqual(unchanged["status"], "unchanged")
        self.assertTrue(unchanged["license_changed"])

        unrev_entry = copy.deepcopy(entry)
        unrev_entry["last_reviewed_sha"] = None
        unreviewed = module.classify_repo(
            unrev_entry,
            {"sha": "10c799ee69bc", "date": "2026-11-27T22:21:56Z", "license": "Apache-2.0", "headline": "New"},
            None,
        )
        self.assertEqual(unreviewed["status"], "unreviewed")

        errored = module.classify_repo(entry, None, "network timeout")
        self.assertEqual(errored["status"], "error")
        self.assertEqual(errored["error"], "network timeout")

    def test_fetch_live_batch_uses_graphql_and_subpath_and_reports_errors(self):
        entries = sample_watchlist()["repos"][:2]

        def fake_run(cmd, capture_output, text, timeout, check):
            if cmd[:3] == ["gh", "api", "graphql"]:
                payload = {
                    "data": {
                        "r0": {
                            "licenseInfo": {"spdxId": "Apache-2.0"},
                            "defaultBranchRef": {
                                "target": {
                                    "oid": "10c799ee69bcdb10b82836403d1531bfcc3d9d24",
                                    "committedDate": "2026-11-27T22:21:56Z",
                                    "messageHeadline": "Cloud update",
                                }
                            },
                        },
                        "r1": {
                            "licenseInfo": {"spdxId": "NONE"},
                            "defaultBranchRef": {
                                "target": {
                                    "oid": "b7b93c36be9b0000000000000000000000000000",
                                    "committedDate": "2026-11-26T09:04:53Z",
                                    "messageHeadline": "Unrelated plugin",
                                }
                            },
                        },
                    }
                }
                return subprocess.CompletedProcess(cmd, 0, json.dumps(payload), "")
            if "repos/cursor/plugins/commits?path=pstack" in cmd[2]:
                sub_payload = [
                    {
                        "sha": "9e278fe4d4ec0000000000000000000000000000",
                        "commit": {
                            "committer": {"date": "2026-11-24T00:41:29Z"},
                            "message": "feat(pstack): add /reframe\n\nBody",
                        },
                    }
                ]
                return subprocess.CompletedProcess(cmd, 0, json.dumps(sub_payload), "")
            return subprocess.CompletedProcess(cmd, 1, "", "unexpected command")

        with patch.object(module.subprocess, "run", side_effect=fake_run):
            live_map, errs = module.fetch_live_batch(entries)
        self.assertEqual(errs, {})
        self.assertEqual(live_map["google/skills"]["sha"], "10c799ee69bc")
        self.assertEqual(live_map["cursor/plugins"]["sha"], "9e278fe4d4ec")
        self.assertEqual(live_map["cursor/plugins"]["headline"], "feat(pstack): add /reframe")

        def fail_run(cmd, capture_output, text, timeout, check):
            return subprocess.CompletedProcess(cmd, 1, "", "rate limited")

        with patch.object(module.subprocess, "run", side_effect=fail_run):
            live_fail, errs_fail = module.fetch_live_batch(entries)
        self.assertEqual(live_fail, {})
        self.assertEqual(sorted(errs_fail.keys()), ["cursor/plugins", "google/skills"])

    def test_discover_untracked_filters_known_and_ignored(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "docs" / "research").mkdir(parents=True)
            (root / "docs" / "research" / "developers.md").write_text(
                "https://github.com/google/skills\n"
                "https://github.com/ffmpeg/ffmpeg\n"
                "https://github.com/neworg/new-skills.git\n",
                encoding="utf-8",
            )
            (root / "docs" / "research" / "sources.md").write_text(
                "https://github.com/neworg/new-skills\n"
                "https://github.com/greglum/agent-toolkit\n",
                encoding="utf-8",
            )
            (root / "THIRD_PARTY_NOTICES.md").write_text("", encoding="utf-8")
            discovered = module.discover_untracked(root, sample_watchlist())
        self.assertEqual(len(discovered), 1)
        self.assertEqual(discovered[0]["repo"], "neworg/new-skills")
        self.assertEqual(
            discovered[0]["files"],
            ["docs/research/developers.md", "docs/research/sources.md"],
        )

    def test_sanitize_untrusted_strips_controls_and_pipes(self):
        cleaned = module.sanitize_untrusted("feat|bad\n\r\tline\x07end", max_len=30)
        self.assertNotIn("|", cleaned)
        self.assertNotIn("\n", cleaned)
        self.assertEqual(cleaned, "feat bad line end")


if __name__ == "__main__":
    unittest.main()
