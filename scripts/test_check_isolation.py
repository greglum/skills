"""Subprocess import, bytecode, and descriptor-pinned helper isolation tests for scripts/check.py."""

import importlib.util
import json
import os
import py_compile
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


class CheckIsolationTests(unittest.TestCase):
    _CORE = ("check.py", "check_leaks.py", "manifests.py", "check_catalog_rules.py")
    _HELPERS = ("markdown_blocks.py", "frontmatter_blocks.py", "bundle_hygiene.py", "codex_policy.py", "inspect_skill.py", "markdown_comments.py", "skill_frontmatter.py")

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)

    def _fake_repo(self, name):
        fake = self.root / name
        (fake / "skills/kept").mkdir(parents=True)
        (fake / "skills/kept/SKILL.md").write_text("---\nname: kept\ndescription: Kept.\n---\n\nBody.\n")
        (fake / "docs").mkdir()
        (fake / "docs/catalog.md").write_text("| Skill | Runs |\n| --- | --- |\n| [`kept`](../skills/kept/SKILL.md) | Automatic |\n")
        (fake / "docs/workflows.md").write_text("[kept](../skills/kept/SKILL.md)\n")
        (fake / "packs.json").write_text(json.dumps({"packs": {"core": ["kept"]}}))
        (fake / ".claude-plugin").mkdir()
        (fake / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "name": "test", "owner": {"name": "Test"},
            "plugins": [{"name": "core", "description": "Core.", "source": "./", "strict": False, "skills": ["./skills/kept"]}],
        }))
        (fake / "harnesses.json").write_text(json.dumps({"codex_only": []}))
        return fake

    def _marker_payload(self, marker, label="executed"):
        return f"from pathlib import Path\nPath({repr(str(marker))}).write_text({label!r})\n"

    def test_symlinked_helper_scripts_exit_before_importing_external_code(self):
        src = Path(__file__).resolve().parent
        marker = self.root / "executed.txt"
        outside = self.root / "outside_helpers"
        outside.mkdir()
        payload = self._marker_payload(marker)
        for name in self._HELPERS:
            (outside / name).write_text(payload)
        for mode in ("scripts_symlink", "skills_symlink"):
            with self.subTest(mode=mode):
                repo = self.root / mode
                (sdir := repo / "scripts").mkdir(parents=True)
                for h in self._CORE:
                    shutil.copy2(src / h, sdir / h)
                if mode == "scripts_symlink":
                    (repo / "skills/harden-skill").mkdir(parents=True)
                    (repo / "skills/harden-skill/scripts").symlink_to(outside)
                else:
                    (ext := self.root / "outside_skills" / "harden-skill/scripts").mkdir(parents=True)
                    for name in self._HELPERS:
                        (ext / name).write_text(payload)
                    (repo / "skills").symlink_to(ext.parent.parent)
                res = subprocess.run([sys.executable, "-B", str(sdir / "check.py")],
                                     capture_output=True, text=True, check=False)
                self.assertNotEqual(res.returncode, 0)
                self.assertIn("symbolic link", res.stdout + res.stderr)
                self.assertFalse(marker.exists())

    def _copy_check_repo(self, name):
        src = Path(__file__).resolve().parent
        hsrc = src.parent / "skills/harden-skill/scripts"
        repo = self._fake_repo(name)
        (sdir := repo / "scripts").mkdir()
        for item in self._CORE:
            shutil.copy2(src / item, sdir / item)
        (hdir := repo / "skills/harden-skill/scripts").mkdir(parents=True)
        for item in self._HELPERS:
            shutil.copy2(hsrc / item, hdir / item)
        (hdir / "test_stub.py").write_text("import unittest\n")
        (repo / "skills/harden-skill/SKILL.md").write_text("---\nname: harden-skill\ndescription: Harden.\n---\n\nBody.\n")
        (repo / "docs/catalog.md").write_text(
            "| Skill | Runs |\n| --- | --- |\n| [`harden-skill`](../skills/harden-skill/SKILL.md) | Automatic |\n"
            "| [`kept`](../skills/kept/SKILL.md) | Automatic |\n"
        )
        (repo / "docs/workflows.md").write_text("[harden-skill](../skills/harden-skill/SKILL.md)\n[kept](../skills/kept/SKILL.md)\n")
        (repo / "packs.json").write_text(json.dumps({"packs": {"core": ["kept", "harden-skill"]}}))
        (repo / ".claude-plugin/marketplace.json").write_text(json.dumps({
            "name": "test", "owner": {"name": "Test"},
            "plugins": [{"name": "core", "description": "Core.", "source": "./", "strict": False, "skills": ["./skills/kept", "./skills/harden-skill"]}],
        }))
        return repo

    def _run_check_subprocess(self, repo, *flags):
        return subprocess.run(
            [sys.executable, *flags, str(repo / "scripts/check.py")],
            env={"PATH": os.environ.get("PATH", ""), "HOME": str(self.root)},
            capture_output=True, text=True, check=False,
        )

    def test_file_bound_imports_ignore_shadowing_package_directory(self):
        repo = self._copy_check_repo("shadow")
        marker = self.root / "shadow_executed.txt"
        pkg = repo / "skills/harden-skill/scripts/bundle_hygiene"
        pkg.mkdir()
        (pkg / "__init__.py").write_text(self._marker_payload(marker, "shadowed"))
        res = self._run_check_subprocess(repo, "-B")
        self.assertFalse(marker.exists())
        self.assertNotIn("shadow", res.stderr.lower())

    def test_stale_pycache_pyc_is_bypassed_by_source_compilation(self):
        repo = self._copy_check_repo("stale_pyc")
        target = repo / "skills/harden-skill/scripts/bundle_hygiene.py"
        real_bytes = target.read_bytes()
        marker = self.root / "pyc_executed.txt"
        payload = self._marker_payload(marker, "pyc").encode("utf-8")
        target.write_bytes(payload + b" " * max(0, len(real_bytes) - len(payload)))
        st = target.stat()
        cfile = Path(importlib.util.cache_from_source(str(target)))
        cfile.parent.mkdir(parents=True, exist_ok=True)
        py_compile.compile(str(target), cfile=str(cfile), invalidation_mode=py_compile.PycInvalidationMode.TIMESTAMP, doraise=True)
        target.write_bytes(real_bytes)
        os.utime(target, ns=(st.st_atime_ns, st.st_mtime_ns))
        res = self._run_check_subprocess(repo, "-I")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(marker.exists())

    def test_isolated_python_ignores_shadowing_stdlib_module_in_scripts(self):
        repo = self._copy_check_repo("shadow_re")
        marker = self.root / "re_shadowed.txt"
        (repo / "scripts/re.py").write_text(self._marker_payload(marker, "re") + "raise ImportError('shadowed')\n")
        res = self._run_check_subprocess(repo, "-I", "-B")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertFalse(marker.exists())

    def test_descriptor_pinned_helper_loading(self):
        import check
        repo = self._copy_check_repo("pinned")
        opened, fds, dirs, real_open, orig = [], [], [], os.open, check._open_dir_chain
        def tr_open(p, fl, *a, **kw):
            opened.append((p, kw.get("dir_fd")))
            fds.append(fd := real_open(p, fl, *a, **kw))
            return fd
        def tr_chain(*a, **kw):
            dirs.append(a[2])
            return orig(*a, **kw)
        saved = {n: sys.modules.pop(n, None) for n in [p[:-3] for p in self._CORE[1:] + self._HELPERS]}
        try:
            with patch("check.REPO", repo.resolve()), patch("os.open", tr_open), patch("check._open_dir_chain", tr_chain):
                loaded = check._load_verified_helpers()
        finally:
            sys.modules.update({n: m for n, m in saved.items() if m is not None})
        self.assertEqual(dirs, [("scripts",), ("skills", "harden-skill", "scripts")])
        self.assertTrue(all(d is not None for p, d in opened if str(p).endswith(".py")))
        self.assertEqual(len(loaded), 10)
        for fd in fds:
            self.assertRaises(OSError, os.fstat, fd)


if __name__ == "__main__":
    unittest.main()
