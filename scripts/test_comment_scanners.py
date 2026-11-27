"""Line-index regression tests for scripts/comment_scanners.py."""

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comment_scanners  # noqa: E402


class LineIndexTests(unittest.TestCase):
    def test_non_lf_separators_keep_line_indexes(self):
        for kind, mark in (("py", "#"), ("sh", "#"), ("js", "//")):
            for sep in ("\x0c", "\u2028"):
                for newline in ("\n", "\r\n"):
                    with self.subTest(kind=kind, sep=sep, newline=newline):
                        source = f"{mark} a{sep}{newline}y = 1;  {mark} c{newline}"
                        finding = comment_scanners.scan_text(source, kind)[-1]
                        self.assertEqual((finding.line, finding.is_inline), (2, True))
        self.assertEqual(comment_scanners.scan_js("/* a\nb\n")[0].standalone_lines, 2)


if __name__ == "__main__":
    unittest.main()
