"""Core functionality unit tests for dream-queue collector."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

import gather  # noqa: E402
import gather_diff  # noqa: E402
import gather_gh  # noqa: E402


def _git_env(name: str = "Dev User", email: str = "dev@example.com") -> dict[str, str]:
    env = os.environ.copy()
    env.update(
        {
            "GIT_CONFIG_GLOBAL": "/dev/null",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_AUTHOR_NAME": name,
            "GIT_AUTHOR_EMAIL": email,
            "GIT_COMMITTER_NAME": name,
            "GIT_COMMITTER_EMAIL": email,
        }
    )
    return env


def _git(
    cwd: Path,
    args: list[str],
    env: dict[str, str] | None = None,
    check: bool = True,
) -> subprocess.CompletedProcess:
    proc = subprocess.run(
        ["git", "-C", str(cwd), *args],
        env=env or _git_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    if check and proc.returncode != 0:
        raise AssertionError(f"git {' '.join(args)} failed: {proc.stderr or proc.stdout}")
    return proc


def _init_repo(root: Path) -> None:
    _git(root, ["init", "-b", "main"])
    _git(root, ["config", "user.name", "Dev User"])
    _git(root, ["config", "user.email", "dev@example.com"])
    (root / "README.md").write_text("# Fixture\n", encoding="utf-8")
    _git(root, ["add", "README.md"])
    _git(root, ["commit", "-m", "Initial commit"])


class GatherTests(unittest.TestCase):
    def test_night_date_cutoff_and_tz(self) -> None:
        early = gather.compute_dates("2026-11-29T04:59:00-08:00")
        self.assertEqual(early["night_date"], "2026-11-28")
        self.assertEqual(early["next_day_date"], "2026-11-29")
        self.assertTrue(early["before_5am"])

        boundary = gather.compute_dates("2026-11-29T05:00:00-08:00")
        self.assertEqual(boundary["night_date"], "2026-11-29")
        self.assertEqual(boundary["next_day_date"], "2026-11-30")
        self.assertFalse(boundary["before_5am"])

        utc_on_pt = gather.compute_dates("2026-11-29T06:00:00Z", tz_arg="America/Los_Angeles")
        self.assertEqual(utc_on_pt["night_date"], "2026-11-28")
        self.assertEqual(utc_on_pt["next_day_date"], "2026-11-29")
        self.assertEqual(utc_on_pt["timezone"], "America/Los_Angeles")

        z_utc = gather.compute_dates("2026-11-29T04:00:00Z")
        self.assertEqual(z_utc["night_date"], "2026-11-28")
        with patch.dict(os.environ, {"TZ": "UTC"}):
            early_explicit = gather.compute_dates("2026-11-29T04:59:00-08:00")
            self.assertEqual(early_explicit["night_date"], "2026-11-28")

    def test_commits_unpushed_markers_and_unset_identity(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "repo"
            repo.mkdir()
            _init_repo(repo)

            (repo / "package-lock.json").write_text("{}\n", encoding="utf-8")
            (repo / "app.py").write_text("x = 1\n", encoding="utf-8")
            (repo / "café.min.js").write_text("var a=1;\n", encoding="utf-8")
            _git(repo, ["add", "package-lock.json", "app.py", "café.min.js"])
            _git(repo, ["commit", "-m", "Add app module"])

            peer_env = _git_env(name="Peer Dev", email="peer@example.com")
            (repo / "peer.txt").write_text("peer\n", encoding="utf-8")
            _git(repo, ["add", "peer.txt"], env=peer_env)
            _git(repo, ["commit", "-m", "Peer update"], env=peer_env)

            _git(repo, ["checkout", "-b", "feat/demo"])
            (repo / "app.py").write_text(
                "x = 1\n++ TODO fake header\n# FIXME: verify line_no\n",
                encoding="utf-8",
            )
            (repo / "package-lock.json").write_text('{"note": "TODO ignore"}\n', encoding="utf-8")
            (repo / "café.min.js").write_text("/* TODO ignore */\n", encoding="utf-8")
            _git(repo, ["config", "diff.mnemonicPrefix", "true"])

            report = gather.gather_report(repo_arg=str(repo), since="2020-01-01", skip_gh=True)
            self.assertTrue(report["is_git_repo"])
            self.assertTrue(report["identity_configured"])
            self.assertEqual(report["since"], "2020-01-01 00:00:00")
            self.assertIn("Add app module", [c["subject"] for c in report["my_commits"]])
            self.assertEqual([o["author"] for o in report["other_authors"]], ["Peer Dev"])

            unpushed = {b["branch"]: b for b in report["unpushed_branches"]["items"]}
            self.assertIn("feat/demo", unpushed)
            self.assertGreaterEqual(report["unpushed_branches"]["total"], 2)

            app_markers = [m for m in report["added_markers"] if m["file"] == "app.py"]
            self.assertEqual([(m["line_no"], m["kind"]) for m in app_markers], [(2, "TODO"), (3, "FIXME")])
            for m in report["added_markers"]:
                self.assertNotIn("line", m)
            marker_files = {m["file"] for m in report["added_markers"]}
            self.assertNotIn("package-lock.json", marker_files)
            self.assertNotIn("café.min.js", marker_files)

            _git(repo, ["config", "--unset", "user.name"])
            _git(repo, ["config", "--unset", "user.email"])
            with patch.dict(
                os.environ,
                {"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1"},
            ):
                no_id = gather.gather_report(repo_arg=str(repo), skip_gh=True)
            self.assertFalse(no_id["identity_configured"])
            self.assertEqual(no_id["my_commits"], [])
            self.assertGreaterEqual(len(no_id["other_authors"]), 2)

            _git(repo, ["config", "user.name", "Dev User"])
            _git(repo, ["config", "user.email", "dev@example.com"])
            _git(repo, ["checkout", "-b", "feat/side-work"])
            (repo / "side.py").write_text("# TODO side marker\n", encoding="utf-8")
            _git(repo, ["add", "side.py"])
            _git(repo, ["commit", "-m", "Side branch work"])
            _git(repo, ["checkout", "feat/demo"])

            head_sha = _git(repo, ["rev-parse", "HEAD"]).stdout.strip()
            lines = []
            for idx in range(100):
                msg = f"Peer bulk {idx:02d}"
                parent = head_sha if idx == 0 else f":{idx}"
                lines.append(
                    f"commit refs/heads/feat/demo\nmark :{idx + 1}\n"
                    f"author Peer Dev <peer@example.com> 1764400{idx:03d} +0000\n"
                    f"committer Peer Dev <peer@example.com> 1764400{idx:03d} +0000\n"
                    f"data {len(msg)}\n{msg}\nfrom {parent}\n"
                )
            imp = subprocess.run(
                ["git", "-C", str(repo), "fast-import", "--quiet"],
                input="".join(lines),
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(imp.returncode, 0, imp.stderr)
            _git(repo, ["reset", "-q", "--mixed", "HEAD"])
            buried = gather.gather_report(repo_arg=str(repo), since="2020-01-01", skip_gh=True)
            buried_subjects = [c["subject"] for c in buried["my_commits"]]
            self.assertIn("Add app module", buried_subjects)
            self.assertIn("Side branch work", buried_subjects)

    def test_conflicts_inward_rename_untracked_config_and_worktrees(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "conflict-repo"
            repo.mkdir()
            _init_repo(repo)

            (repo / "shared.txt").write_text("base\n", encoding="utf-8")
            (repo / "move-me.md").write_text("note\n", encoding="utf-8")
            _git(repo, ["add", "shared.txt", "move-me.md"])
            _git(repo, ["commit", "-m", "Add shared"])

            _git(repo, ["checkout", "-b", "side"])
            (repo / "shared.txt").write_text("side-change\n", encoding="utf-8")
            _git(repo, ["commit", "-am", "Side change"])

            _git(repo, ["checkout", "main"])
            (repo / "shared.txt").write_text("main-change\n", encoding="utf-8")
            _git(repo, ["commit", "-am", "Main change"])
            self.assertNotEqual(_git(repo, ["merge", "side"], check=False).returncode, 0)

            conflict_report = gather.gather_report(repo_arg=str(repo), skip_gh=True)
            self.assertEqual(conflict_report["repository"]["active_op"], "merge")
            self.assertEqual(conflict_report["repository"]["unmerged"]["paths"], ["shared.txt"])
            self.assertEqual(conflict_report["repository"]["status"]["unmerged"]["paths"], ["shared.txt"])

            wt_root = Path(tmp) / "wt repo "
            wt_root.mkdir()
            _init_repo(wt_root)
            (wt_root / "move-me.md").write_text("note\n", encoding="utf-8")
            _git(wt_root, ["add", "move-me.md"])
            _git(wt_root, ["commit", "-m", "Add move-me"])
            _git(wt_root, ["config", "status.showUntrackedFiles", "no"])
            (wt_root / "drafts").mkdir()
            (wt_root / "drafts" / "a.txt").write_text("a\n", encoding="utf-8")
            (wt_root / "drafts" / "b.txt").write_text("b\n", encoding="utf-8")
            (wt_root / ".dreams").mkdir()
            _git(wt_root, ["mv", "move-me.md", ".dreams/moved.md"])

            wt_sibling = Path(tmp) / "wt sibling"
            _git(wt_root, ["worktree", "add", "-b", "wip/branch", str(wt_sibling)])
            _git(wt_root, ["worktree", "lock", str(wt_sibling)])
            (wt_sibling / "draft.txt").write_text("uncommitted\n", encoding="utf-8")

            wt_report = gather.gather_report(repo_arg=str(wt_root), skip_gh=True)
            self.assertIn("move-me.md", wt_report["repository"]["status"]["staged"]["paths"])
            self.assertEqual(wt_report["repository"]["status"]["untracked"]["total"], 2)
            by_branch = {wt["branch"]: wt for wt in wt_report["worktrees"]}
            self.assertTrue(by_branch["wip/branch"]["locked"])
            self.assertEqual(by_branch["wip/branch"]["dirty_count"], 1)
            self.assertTrue(by_branch["wip/branch"]["no_upstream"])

            (wt_sibling / "tracked-sib.txt").write_text("sib-v1\n", encoding="utf-8")
            _git(wt_sibling, ["add", "tracked-sib.txt"])
            _git(wt_sibling, ["commit", "-m", "Add sib tracked"])
            (wt_sibling / "tracked-sib.txt").write_text("sib-v2\n", encoding="utf-8")
            wt_unstaged = gather.gather_report(repo_arg=str(wt_root), skip_gh=True)
            _git(wt_sibling, ["add", "tracked-sib.txt"])
            wt_staged = gather.gather_report(repo_arg=str(wt_root), skip_gh=True)
            self.assertNotEqual(wt_unstaged["state_fingerprint"], wt_staged["state_fingerprint"])

    def test_dreams_gitignore_fingerprint_since_auto_and_text_cli(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "dreams-repo"
            repo.mkdir()
            _init_repo(repo)
            (repo / "work.txt").write_text("v1\n", encoding="utf-8")
            _git(repo, ["add", "work.txt"])
            _git(repo, ["commit", "-m", "Add work"])

            dreams_dir = repo / ".dreams"
            dreams_dir.mkdir()
            (dreams_dir / "2026-11-27.md").write_text("Branch: old | HEAD: 1111111\n", encoding="utf-8")
            (dreams_dir / "2026-11-28.md").write_text("Branch: main | HEAD: 2222222\n", encoding="utf-8")
            (dreams_dir / "2026-11-28-2.md").write_text(
                "# Dream Queue: 2026-11-28\nWritten: 2026-11-28T22:30:00-08:00\n"
                "Branch: main | HEAD: 3333333\nFingerprint: 0000000000000000\n",
                encoding="utf-8",
            )

            now = "2026-11-28T23:00:00-08:00"
            before = gather.gather_report(repo_arg=str(repo), since="auto", now_arg=now, skip_gh=True)
            self.assertEqual(before["dreams"]["dreams_ignored_by_git"], "no")
            self.assertEqual(before["dreams"]["next_dream_filename"], "2026-11-28-3.md")
            self.assertEqual(before["dreams"]["previous_dream"]["path"], ".dreams/2026-11-28-2.md")
            self.assertEqual(before["dreams"]["previous_dream_age_days"], 0)
            self.assertEqual(before["since"], "2026-11-28T22:30:00-08:00")
            self.assertEqual(before["fingerprint_matches"], "no")

            (dreams_dir / ".gitignore").write_text("*\n", encoding="utf-8")
            (repo / "work.txt").write_text("v2\n", encoding="utf-8")
            r1 = gather.gather_report(repo_arg=str(repo), now_arg=now, skip_gh=True)
            (repo / "work.txt").write_text("v3\n", encoding="utf-8")
            r2 = gather.gather_report(repo_arg=str(repo), now_arg=now, skip_gh=True)
            self.assertEqual(r1["dreams"]["dreams_ignored_by_git"], "yes")
            self.assertNotEqual(r1["state_fingerprint"], r2["state_fingerprint"])

            out_buf = io.StringIO()
            with contextlib.redirect_stdout(out_buf):
                rc = gather.main(["--repo", str(repo), "--now", now, "--skip-gh"])
            self.assertEqual(rc, 0)
            txt = out_buf.getvalue()
            self.assertIn("state_fingerprint:", txt)
            self.assertIn("fingerprint_matches:", txt)
            self.assertIn("previous_dream_age_days=0", txt)
            self.assertIn("## Worktrees", txt)
            self.assertIn("next_dream_filename: 2026-11-28-3.md", txt)

            (dreams_dir / "2026-11-28-2.md").write_text(
                "# Dream Queue: 2026-11-28\nWritten: <YYYY-MM-DD HH:MM TZ>\n",
                encoding="utf-8",
            )
            bad_wr = gather.gather_report(repo_arg=str(repo), since="auto", now_arg=now, skip_gh=True)
            self.assertEqual(bad_wr["since"], "2026-11-28 00:00:00")

            gh_a = {"status": "ok", "my_prs": [{"number": 1, "updated_at": "2026-11-28T10:00:00Z"}], "review_requests": [], "assigned_issues": [], "default_branch_runs": []}
            gh_b = {"status": "ok", "my_prs": [{"number": 1, "updated_at": "2026-11-28T11:00:00Z"}], "review_requests": [], "assigned_issues": [], "default_branch_runs": []}
            fp_a = gather_diff.compute_state_fingerprint(r1["repository"], "abc", r1["worktrees"], r1["unpushed_branches"], gh_a)
            fp_b = gather_diff.compute_state_fingerprint(r1["repository"], "abc", r1["worktrees"], r1["unpushed_branches"], gh_b)
            self.assertNotEqual(fp_a, fp_b)

    def test_non_git_directory_and_bare_repo(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "plain"
            folder.mkdir()
            (folder / "TODO.md").write_text("- item\n", encoding="utf-8")
            dreams_dir = folder / ".dreams"
            dreams_dir.mkdir()
            (dreams_dir / "2026-11-28.md").write_text("# Dream Queue\n", encoding="utf-8")

            report = gather.gather_report(repo_arg=str(folder), now_arg="2026-11-28T23:00:00-08:00", skip_gh=True)
            self.assertFalse(report["is_git_repo"])
            self.assertFalse(report["is_bare_repo"])
            self.assertEqual([p["path"] for p in report["plan_files"]], ["TODO.md"])
            self.assertEqual(report["dreams"]["previous_dream"]["path"], ".dreams/2026-11-28.md")

            bare = Path(tmp) / "bare.git"
            bare.mkdir()
            _git(bare, ["init", "--bare"])
            bare_report = gather.gather_report(repo_arg=str(bare), skip_gh=True)
            self.assertFalse(bare_report["is_git_repo"])
            self.assertTrue(bare_report["is_bare_repo"])
            self.assertEqual(bare_report["worktrees"][0]["skip_reason"], "bare")

    def test_github_rollup_errors_and_auth_flags(self) -> None:
        self.assertEqual(gather_gh.parse_github_repo("https://github.com/example/app.git?token=x"), "example/app")
        self.assertIsNone(gather_gh.parse_github_repo("https://github.com/-bad/app.git"))

        pr_payload = json.dumps([
            {"number": 42, "title": "Check PR", "headRefName": "fix/auth", "isDraft": False, "reviewDecision": "APPROVED", "statusCheckRollup": [{"name": "ci", "status": "COMPLETED", "conclusion": "CANCELLED"}], "updatedAt": "2026-11-28T23:00:00Z", "comments": {"totalCount": 3}},
            {"number": 43, "title": "Stale Check PR", "headRefName": "fix/stale", "isDraft": False, "reviewDecision": "", "statusCheckRollup": [{"name": "ci", "status": "COMPLETED", "conclusion": "STALE"}, {"name": "lint", "status": "COMPLETED", "conclusion": None}], "updatedAt": "2026-11-28T23:00:00Z", "comments": []},
        ])
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            seen_cmds: list[list[str]] = []

            def fake_run(cmd, cwd, env, capture_output, text, shell, check, timeout):
                seen_cmds.append(cmd)
                if cmd[:2] == ["gh", "auth"]:
                    return SimpleNamespace(returncode=0, stdout="Logged in", stderr="")
                if "--author" in cmd:
                    return SimpleNamespace(returncode=0, stdout=pr_payload, stderr="")
                if "--search" in cmd:
                    return SimpleNamespace(returncode=1, stdout="", stderr="HTTP 429 secondary rate limit")
                return SimpleNamespace(returncode=0, stdout="[]", stderr="")

            with patch("gather_gh.shutil.which", return_value="/usr/local/bin/gh"), patch("gather_gh.subprocess.run", side_effect=fake_run):
                res = gather_gh.collect_github(repo, "git@github.com:example/app.git", "main")
                self.assertEqual(seen_cmds[0], ["gh", "auth", "status", "--active", "--hostname", "github.com", "--no-refresh"])
                self.assertEqual(res["status"], "partial")
                self.assertEqual(res["section_errors"]["review_requests"], "rate-limited")
                self.assertEqual(res["my_prs"][0]["check_state"], "fail")
                self.assertEqual(res["my_prs"][0]["comment_count"], 0)
                self.assertEqual(res["my_prs"][1]["check_state"], "pending")

            def all_fail(cmd, cwd, env, capture_output, text, shell, check, timeout):
                if cmd[:2] == ["gh", "auth"]:
                    return SimpleNamespace(returncode=0, stdout="", stderr="")
                return SimpleNamespace(returncode=1, stdout="", stderr="secret ghp_AbCdEfGhIjKlMnOpQrStUvWxYz")

            with patch("gather_gh.shutil.which", return_value="/usr/local/bin/gh"), patch("gather_gh.subprocess.run", side_effect=all_fail):
                err_res = gather_gh.collect_github(repo, "git@github.com:example/app.git", "main")
                self.assertEqual(err_res["status"], "error")
                self.assertNotIn("ghp_", json.dumps(err_res))


if __name__ == "__main__":
    unittest.main()
