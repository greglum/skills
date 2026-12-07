"""Exercise the tape linter CLI using local tapes that are never executed."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("check_tape.py")
SETTINGS = 'Set Shell "bash"\nSet FontSize 18\nSet Width 960\nSet Height 540\n'


class TapeLintCLI(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.cwd = Path(temporary.name)

    def check(self, tapes, *flags):
        for name, source in tapes.items():
            if source is not None:
                (self.cwd / name).write_text(source, encoding="utf-8")
        command = [sys.executable, "-B", "-I", str(SCRIPT), *tapes, "--json", *flags]
        result = subprocess.run(command, cwd=self.cwd, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)["findings"]

    def test_clean_tape_with_comments_quotes_and_visible_wait(self):
        tape = ('# Source ignored.tape\nOutput `demo #1.mp4`\n' + SETTINGS +
                'Env GITHUB_TOKEN "<DEMO_TOKEN>"\nEnv GIT_AUTHOR_NAME "Demo User"\n'
                'Env KEYBOARD_LAYOUT "us"\nScreenshot frame.png\n'
                'Type "echo Source"\nEnter\n'
                'Wait+Line@1s /Source done/\nSleep 1s\n')
        self.assertEqual(self.check({"demo.tape": tape}, "--strict"), (0, []))

    def test_screenshot_traversal_and_duplicate_are_rejected(self):
        tape = 'Output demo.mp4\nScreenshot ../../escape.png\n' + SETTINGS
        status, findings = self.check({"demo.tape": tape})
        self.assertEqual(status, 1)
        self.assertEqual([item["code"] for item in findings], ["output-path"])

        dup = 'Output demo.png\nScreenshot demo.png\n' + SETTINGS
        status, findings = self.check({"demo.tape": dup})
        self.assertEqual(status, 1)
        self.assertEqual([item["code"] for item in findings], ["duplicate-output"])

    def test_output_must_be_present_nonempty_and_relative_to_render_directory(self):
        (self.cwd / "outbound").symlink_to(self.cwd.parent, target_is_directory=True)
        (self.cwd / "outbound\\").symlink_to(self.cwd.parent, target_is_directory=True)
        for output, expected in (("", "output-required"),
                                 ("Output # missing path\n", "output-required"),
                                 ('Output ""\n', "output-required"),
                                 ("Output ../escape.mp4\n", "output-path"),
                                 ('Output "media/../../escape.mp4"\n', "output-path"),
                                 ('Output "/tmp/escape.mp4"\n', "output-path"),
                                 ('Output "C:/escape.mp4"\n', "output-path"),
                                 ("Output outbound/escape.mp4\n", "output-path"),
                                 ('Output "outbound\\/escape.mp4"\n', "output-path")):
            with self.subTest(output=output):
                status, findings = self.check({"demo.tape": output + SETTINGS})
                self.assertEqual(status, 1)
                self.assertEqual([item["code"] for item in findings], [expected])

    def test_duplicate_normalized_output_is_reported_on_the_second_directive(self):
        tape = 'Output "demo.mp4"\nOutput ./media/../demo.mp4\n' + SETTINGS
        status, findings = self.check({"demo.tape": tape, "other.tape": "Output demo.mp4\n" + SETTINGS})
        self.assertEqual(status, 1)
        self.assertEqual([(item["path"], item["line"], item["code"]) for item in findings],
                         [("demo.tape", 2, "duplicate-output")])

    def test_source_is_a_hard_error_including_after_another_command(self):
        for command in ("Source other.tape", "Enter Source other.tape"):
            with self.subTest(command=command):
                status, findings = self.check({"demo.tape": "Output demo.mp4\n" + SETTINGS + command})
                self.assertEqual(status, 1)
                self.assertEqual([(item["code"], item["severity"]) for item in findings], [("source", "error")])

    def test_secret_env_detects_keys_and_prefixes_without_echoing_values(self):
        for key, value in (("GITHUB_TOKEN", "ghp_fixture_value"), ("API_PASSWORD", "fixture-value"),
                           ("SETTING", "sk-fixture-value"), ("SETTING", "AKIAFIXTUREVALUE"),
                           ("SETTING", "gho_fixture_value")):
            with self.subTest(key=key, value=value):
                tape = f'Output demo.mp4\n{SETTINGS}Env {key} "{value}"\n'
                status, findings = self.check({"demo.tape": tape})
                self.assertEqual(status, 1)
                self.assertEqual([item["code"] for item in findings], ["secret-env"])
                self.assertNotIn(value, json.dumps(findings))

        bare_env = f'Output demo.mp4\n{SETTINGS}Env TOKEN\nType "x"\n'
        self.assertEqual(self.check({"demo.tape": bare_env}), (0, []))

        for multiline in (
            f'Output demo.mp4\n{SETTINGS}Env API_KEY\n"ghp_multiline_secret"\n',
            f'Output demo.mp4\n{SETTINGS}Env API_KEY =\n"multiline-password"\n',
        ):
            with self.subTest(multiline=multiline):
                status, findings = self.check({"demo.tape": multiline})
                self.assertEqual(status, 1)
                self.assertEqual([item["code"] for item in findings], ["secret-env"])
                self.assertNotIn("multiline", json.dumps(findings))

    def test_symlink_tape_returns_exit_two(self):
        real = self.cwd / "real.tape"
        real.write_text("Output demo.mp4\n" + SETTINGS, encoding="utf-8")
        link = self.cwd / "link.tape"
        link.symlink_to(real)
        status, findings = self.check({"link.tape": None})
        self.assertEqual(status, 2)
        self.assertEqual([item["code"] for item in findings], ["read-error"])

    def test_require_sleep_and_unpinned_dimensions_are_warnings_unless_strict(self):
        tape = "Output demo.mp4\nRequire my-cli\nSet Width 0\nSleep 1s\n"
        for flags, code, level in (((), 0, "warning"), (("--strict",), 1, "error")):
            with self.subTest(flags=flags):
                status, findings = self.check({"demo.tape": tape}, *flags)
                self.assertEqual(status, code)
                self.assertEqual([item["code"] for item in findings],
                                 ["require", "sleep-without-wait", "unpinned-dimension", "unpinned-dimension"])
                self.assertEqual({item["severity"] for item in findings}, {level})

    def test_unreadable_tape_has_exit_two_even_with_a_lint_error(self):
        status, findings = self.check({"missing.tape": None, "bad.tape": SETTINGS})
        self.assertEqual(status, 2)
        self.assertEqual([item["code"] for item in findings], ["read-error", "output-required"])


if __name__ == "__main__":
    unittest.main()
