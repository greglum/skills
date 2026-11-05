import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location("sync_public", Path(__file__).with_name("sync_public.py"))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args], stderr=subprocess.STDOUT)


def commit(root):
    git(root, "add", ".")
    git(root, "-c", "user.name=Fixture", "-c", "user.email=fixture",
        "commit", "-qm", "Fixture")


class ExportedTreeTests(unittest.TestCase):
    def test_exported_head_passes_verify(self):
        # A public guide can link a file the export drops, which only fails once exported.
        with tempfile.TemporaryDirectory(prefix="skills-exported-") as directory:
            root = Path(directory)
            for name, (data, mode) in module.snapshot(module.SOURCE, "HEAD").items():
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(data)
                path.chmod(mode)
            result = subprocess.run(["sh", str(root / "scripts/verify.sh")], capture_output=True, text=True,
                                    check=False)
            self.assertEqual(result.returncode, 0, (result.stdout + result.stderr)[-3000:])


class SnapshotSyncTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.source = Path(self.temp.name) / "source"
        self.target = Path(self.temp.name) / "target"
        for root in (self.source, self.target):
            root.mkdir()
            git(root, "init", "-q")
            # Fixtures have no repository hooks; exercise the sync's file boundary only.
            git(root, "config", "core.hooksPath", str(Path(self.temp.name) / "no-hooks"))
        git(self.target, "remote", "add", "origin", "https://github.com/greglum/agent-toolkit.git")
        for name in ("README.md", "LICENSE", "scripts/verify.sh"):
            path = self.source / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text("portable\n")
        (self.source / "scripts/verify.sh").chmod(0o755)
        (self.source / "docs/research").mkdir(parents=True)
        (self.source / "docs/research/private.md").write_text("private research\n")
        (self.source / ".gitattributes").write_text("docs/research export-ignore\n")
        (self.source / ".gitignore").write_text("local-only\n")
        commit(self.source)
        (self.target / "obsolete.md").write_text("old public content\n")
        (self.target / ".gitignore").write_text("local-only\n")
        commit(self.target)

    def test_public_check_workflow_survives_a_snapshot(self):
        workflow = self.target / ".github/workflows/check.yml"
        workflow.parent.mkdir(parents=True)
        workflow.write_text("name: Check\n")
        commit(self.target)
        result = module.sync(self.source, "HEAD", self.target, apply=True)
        self.assertNotIn(".github/workflows/check.yml", result["removed"])
        self.assertEqual(workflow.read_text(), "name: Check\n")

    def test_snapshot_preserves_history_modes_and_local_files(self):
        (self.target / "local-only").write_text("preserve\n")
        head = git(self.target, "rev-parse", "HEAD")
        before = git(self.target, "status", "--porcelain")
        result = module.sync(self.source, "HEAD", self.target)
        self.assertFalse(result["applied"])
        self.assertEqual(git(self.target, "status", "--porcelain"), before)
        module.sync(self.source, "HEAD", self.target, apply=True)
        self.assertEqual(git(self.target, "rev-parse", "HEAD"), head)
        self.assertFalse((self.target / "obsolete.md").exists())
        self.assertFalse((self.target / "docs/research").exists())
        self.assertTrue((self.target / "scripts/verify.sh").stat().st_mode & 0o111)
        self.assertEqual((self.target / "local-only").read_text(), "preserve\n")
        commit(self.target)
        repeated = module.sync(self.source, "HEAD", self.target)
        self.assertEqual((repeated["changed"], repeated["removed"]), ([], []))

    def test_only_committed_attributes_control_snapshot_contents(self):
        (self.source / "prototype.txt").write_text("unadopted prototype\n")
        (self.source / ".gitattributes").write_text(
            "docs/research export-ignore\nprototype.txt export-ignore\n")
        commit(self.source)
        revision = git(self.source, "rev-parse", "HEAD").decode().strip()
        (self.source / ".git/info/attributes").write_text("prototype.txt -export-ignore\n")
        attributes = Path(self.temp.name) / "local-attributes"
        attributes.write_text("README.md export-ignore\nprototype.txt -export-ignore\n")
        git(self.source, "config", "core.attributesFile", str(attributes))
        config = Path(self.temp.name) / "global-config"
        config.write_text("[core]\nattributesFile = " + str(attributes) + "\n")
        (self.source / ".gitattributes").write_text("")
        with patch.dict("os.environ", {"GIT_CONFIG_GLOBAL": str(config)}):
            files = module.snapshot(self.source, revision)
        self.assertIn("README.md", files)
        self.assertNotIn("prototype.txt", files)
        self.assertNotIn("docs/research/private.md", files)

    def test_rejects_wrong_target_dirty_state_and_private_export(self):
        git(self.target, "remote", "set-url", "origin", "https://example.invalid/other")
        with self.assertRaisesRegex(ValueError, "origin"):
            module.sync(self.source, "HEAD", self.target, apply=True)
        git(self.target, "remote", "set-url", "origin", "https://github.com/greglum/agent-toolkit.git")
        (self.target / "draft").write_text("preserve\n")
        with self.assertRaisesRegex(ValueError, "clean"):
            module.sync(self.source, "HEAD", self.target, apply=True)
        (self.target / "draft").unlink()
        # An ignored input collision must also fail before removing any public file.
        (self.target / "local-only").write_text("preserve\n")
        (self.source / "local-only").write_text("collision\n")
        git(self.source, "add", "-f", "local-only")
        commit(self.source)
        with self.assertRaisesRegex(ValueError, "unmanaged"):
            module.sync(self.source, "HEAD", self.target, apply=True)
        self.assertTrue((self.target / "obsolete.md").exists())
        (self.source / ".gitattributes").write_text("")
        commit(self.source)
        with self.assertRaisesRegex(ValueError, "internal"):
            module.sync(self.source, "HEAD", self.target, apply=True)


if __name__ == "__main__":
    unittest.main()
