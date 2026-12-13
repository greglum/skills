import json
import tempfile
import unittest
from pathlib import Path

import check_observations as co

MANIFEST = ([0.0, 1.0, 2.0, 3.0], 1.0)


def card(**changes):
    base = {
        "rights": "study-only",
        "jobs": ["timing", "easing"],
        "moments": [{"start": 1.0, "end": 2.0, "basis": "measured", "note": "title lands"}],
    }
    base.update(changes)
    return base


class CheckCard(unittest.TestCase):
    def test_clean_card_passes(self):
        self.assertEqual(co.check_card(card(), MANIFEST), [])

    def test_estimated_moment_needs_no_manifest(self):
        moments = [{"start": 9.0, "basis": "estimated"}]
        self.assertEqual(co.check_card(card(moments=moments)), [])

    def test_measured_moment_absent_from_manifest_fails(self):
        moments = [{"start": 7.5, "basis": "measured"}]
        errors = co.check_card(card(moments=moments), MANIFEST)
        self.assertTrue(any("not within" in e for e in errors), errors)

    def test_measured_end_past_manifest_fails(self):
        moments = [{"start": 2.0, "end": 9.0, "basis": "measured"}]
        self.assertTrue(any("measured end" in e for e in co.check_card(card(moments=moments), MANIFEST)))

    def test_measured_without_manifest_fails(self):
        self.assertTrue(any("--manifest" in e for e in co.check_card(card())))

    def test_end_before_start_fails(self):
        moments = [{"start": 2.0, "end": 1.0, "basis": "estimated"}]
        self.assertTrue(any("end must be" in e for e in co.check_card(card(moments=moments))))

    def test_negative_start_fails(self):
        moments = [{"start": -1, "basis": "estimated"}]
        self.assertTrue(co.check_card(card(moments=moments)))

    def test_missing_rights_fails(self):
        changed = card()
        del changed["rights"]
        self.assertTrue(any("rights" in e for e in co.check_card(changed, MANIFEST)))
        self.assertTrue(co.check_card(card(rights="  "), MANIFEST))

    def test_job_count_bounds(self):
        self.assertTrue(co.check_card(card(jobs=[]), MANIFEST))
        four = ["timing", "easing", "pacing", "transition"]
        self.assertTrue(any("1 to 3" in e for e in co.check_card(card(jobs=four), MANIFEST)))
        three = four[:3]
        self.assertEqual(co.check_card(card(jobs=three), MANIFEST), [])

    def test_video_attachment_fails(self):
        self.assertTrue(co.check_card(card(preview="media/clip.mp4"), MANIFEST))


class Files(unittest.TestCase):
    def run_cli(self, name, text, manifest=None):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp, name)
            path.write_text(text)
            args = [str(path)]
            if manifest is not None:
                mpath = Path(tmp, "manifest.json")
                mpath.write_text(manifest)
                args += ["--manifest", str(mpath)]
            return co.main(args)

    def test_markdown_card_round_trip(self):
        good = "---\nrights: cleared\njobs: [timing, easing]\n---\n# Card\n## Moments\n- start=1.0 end=2.0 basis=measured: lands\n"
        manifest = json.dumps({"every_seconds": 1.0, "samples": [{"seconds": 0.0}, {"seconds": 1.0}, {"seconds": 2.0}]})
        self.assertEqual(self.run_cli("card.md", good, manifest), 0)
        late = good.replace("end=2.0", "end=8.0")
        self.assertEqual(self.run_cli("card.md", late, manifest), 1)

    def test_block_list_jobs_parse(self):
        text = "---\nrights: owned\njobs:\n  - \"timing\"\n  - easing\n---\n# Card\n"
        self.assertEqual(self.run_cli("card.md", text), 0)
        four = text.replace("  - easing\n", "  - easing\n  - pacing\n  - transition\n")
        self.assertEqual(self.run_cli("card.md", four), 1)

    def test_frontmatter_moments_parse_and_validate(self):
        text = (
            "---\n"
            "rights: \"study-stills\"\n"
            "jobs: [\"motion-timing\", \"diagram-grammar\"]\n"
            "moments:\n"
            "  - start: 2\n"
            "    end: 8\n"
            "    note: \"First cluster stays readable.\"\n"
            "    basis: \"estimated\"\n"
            "---\n# Card\n"
        )
        self.assertEqual(self.run_cli("card.md", text), 0)
        bad_order = text.replace("    end: 8\n", "    end: 1\n")
        self.assertEqual(self.run_cli("card.md", bad_order), 1)

    def test_bad_manifest_is_unavailable(self):
        self.assertEqual(self.run_cli("card.json", json.dumps(card()), "{}"), 2)


if __name__ == "__main__":
    unittest.main()
