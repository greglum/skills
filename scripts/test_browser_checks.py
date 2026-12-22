"""Pin browser-selection failures at the collector CLI boundaries, without launching browsers."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SKILLS = ("diagram-design", "fit-surface", "interactive-3d", "web-app-design")
CODE_FILM_SCRIPTS = (("check_layout.mjs", False), ("render_code_film.mjs", True))


class BrowserSelectionChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.node = shutil.which("node")
        self.assertIsNotNone(self.node, "Node.js 18+ is required")
        self.mock = self.root / "playwright.mjs"
        self.mock.write_text(
            "import { writeFileSync } from 'node:fs';\n"
            "export const chromium = { launch: async options => {\n"
            "writeFileSync(process.env.MOCK_LAUNCH_LOG, JSON.stringify(options));\n"
            "throw new Error('MOCK_LAUNCH_ONLY'); }};\n"
        )

    def executable(self, relative, mode=0o700):
        path = self.root / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("#!/bin/sh\nexit 99\n")
        path.chmod(mode)
        return path

    def probe(self, skill, configured):
        directory = self.root / skill
        directory.mkdir(exist_ok=True)
        attempt = Path(tempfile.mkdtemp(prefix="probe-", dir=directory))
        output = attempt / "evidence"
        marker = attempt / "launch.json"
        env = os.environ.copy()
        env.pop("CHROME_PATH", None)
        env["MOCK_LAUNCH_LOG"] = str(marker)
        if configured is not None:
            env["CHROME_PATH"] = str(configured)
        if skill == "web-app-design":
            script = "check-variant-browser.mjs"
            arguments = [str(self.mock), str(self.mock), str(output)]
        elif skill == "interactive-3d":
            script = "check-webgl-browser.mjs"
            arguments = [str(self.mock), str(self.mock), str(output)]
        else:
            script = "check-browser.mjs"
            arguments = [str(self.mock), str(output)]
        result = subprocess.run(
            [self.node, str(REPO / "skills" / skill / "scripts" / script), *arguments],
            env=env, text=True, capture_output=True, check=False,
        )
        return result, output, marker

    def probe_code_film(self, script, is_file_dest, configured):
        directory = self.root / f"code-film-{script}"
        directory.mkdir(exist_ok=True)
        attempt = Path(tempfile.mkdtemp(prefix="probe-", dir=directory))
        output = attempt / ("out.mp4" if is_file_dest else "evidence")
        marker = attempt / "launch.json"
        env = os.environ.copy()
        env.pop("CHROME_PATH", None)
        env["MOCK_LAUNCH_LOG"] = str(marker)
        if configured is not None:
            env["CHROME_PATH"] = str(configured)
        result = subprocess.run(
            [self.node, str(REPO / "skills" / "code-film" / "scripts" / script), str(self.mock), str(self.mock), str(output)],
            env=env, text=True, capture_output=True, check=False,
        )
        return result, output, marker

    def assert_rejected(self, configured):
        for skill in SKILLS:
            with self.subTest(skill=skill):
                result, output, marker = self.probe(skill, configured)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("CHROME_PATH", result.stderr)
                self.assertFalse(marker.exists(), result.stderr)
                self.assertFalse(output.exists(), "Rejected configuration created evidence output")
        for script, is_file_dest in CODE_FILM_SCRIPTS:
            with self.subTest(skill="code-film", script=script):
                result, output, marker = self.probe_code_film(script, is_file_dest, configured)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn("CHROME_PATH", result.stderr)
                self.assertFalse(marker.exists(), result.stderr)
                self.assertFalse(output.exists(), "Rejected configuration created evidence output")

    def test_installed_chrome_and_disguised_alias_reject_before_output(self):
        installed = self.executable("Google Chrome.app/Contents/MacOS/Google Chrome")
        variants = [installed,
                    self.executable("Google Chrome Beta.app/Contents/MacOS/Google Chrome Beta"),
                    self.executable("bin/google-chrome-stable")]
        alias = self.root / "chrome-headless-shell"
        alias.symlink_to(installed)
        for path in [*variants, alias]:
            with self.subTest(configured=path.name):
                self.assert_rejected(path)

    def test_unusable_explicit_browser_rejects_before_output(self):
        for path in [self.root / "missing", self.executable("no-execute", 0o600), self.root]:
            with self.subTest(configured=path.name):
                self.assert_rejected(path)

    def test_bundled_default_and_explicit_browser_preserve_launch_options(self):
        shell = self.executable("bundled/chrome-headless-shell")
        alias = self.root / "selected-browser"
        alias.symlink_to(shell)
        for index, configured in enumerate([None, "", shell, alias]):
            for skill in SKILLS:
                with self.subTest(skill=skill, configured=configured):
                    result, output, marker = self.probe(skill, configured)
                    self.assertIn("MOCK_LAUNCH_ONLY", result.stderr)
                    self.assertNotEqual(result.returncode, 0)
                    options = json.loads(marker.read_text())
                    expected = {"headless": True}
                    if index >= 2:
                        expected["executablePath"] = str(shell)
                    self.assertEqual(options, expected)
                    self.assertTrue(output.is_dir())
                    marker.unlink()
            for script, is_file_dest in CODE_FILM_SCRIPTS:
                with self.subTest(skill="code-film", script=script, configured=configured):
                    result, output, marker = self.probe_code_film(script, is_file_dest, configured)
                    self.assertIn("MOCK_LAUNCH_ONLY", result.stderr)
                    self.assertNotEqual(result.returncode, 0)
                    options = json.loads(marker.read_text())
                    expected = {"headless": True}
                    if index >= 2:
                        expected["executablePath"] = str(shell)
                    self.assertEqual(options, expected)
                    self.assertFalse(output.exists(), "Failed launch must preserve absent destination")
                    marker.unlink()


if __name__ == "__main__":
    unittest.main()
