"""Check framing and exit status through the scene contract CLI."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


SCRIPT = Path(__file__).with_name("check_scene_contract.py")


def scene():
    return {
        "schema": 1, "frame": {"width": 200, "height": 100, "fps": 2}, "up": "Y",
        "cameras": [{"name": "camera", "focal_mm": 50, "sensor_mm": 50, "sensor_fit": "AUTO",
                     "keys": [{"t": 0, "position": [0, 0, 0], "target": [0, 0, -1]}]}],
        "subjects": [{"name": "prop", "role": "hero", "camera": "camera",
                      "keys": [{"t": 0, "bbox_min": [-1, -0.5, -5], "bbox_max": [1, 0.5, -4]}]}],
    }


class SceneContractCLI(unittest.TestCase):
    def run_cli(self, source, *args):
        result = subprocess.run([sys.executable, "-B", "-I", str(SCRIPT), *args], input=source,
                                text=True, capture_output=True, timeout=10)
        self.assertEqual(result.stderr, "")
        return result.returncode, json.loads(result.stdout)

    def check(self, contract, status=0):
        code, report = self.run_cli(json.dumps(contract))
        self.assertEqual(code, status, report)
        self.assertEqual(report["status"], ("PASS", "FAIL", "INVALID")[status])
        return report

    def test_projection_matches_between_y_up_and_z_up(self):
        for up in ("Y", "Z"):
            with self.subTest(up=up):
                contract = scene()
                if up == "Z":
                    contract["up"] = up
                    contract["cameras"][0]["keys"][0]["target"] = [0, 1, 0]
                    contract["subjects"][0]["keys"][0].update(
                        bbox_min=[-1, 4, -0.5], bbox_max=[1, 5, 0.5])
                report = self.check(contract)
                self.assertEqual(report["cameras"][0]["pitch_deg"], [0, 0])
                self.assertEqual(report["subjects"][0]["viewport_bounds"], [0.25, 0.25, 0.75, 0.75])
                self.assertEqual(report["subjects"][0]["required_safe_fraction"], 0.5)
                self.assertIsNone(report["subjects"][0]["first_behind_camera_t"])

    def test_sensor_fit_uses_the_selected_axis_at_each_aspect(self):
        for fit, dimensions, bounds in (
            ("AUTO", (100, 200), [0, 0.375, 1, 0.625]),
            ("VERTICAL", (200, 100), [0.375, 0.375, 0.625, 0.625]),
            ("HORIZONTAL", (100, 200), [0.25, 0.4375, 0.75, 0.5625]),
        ):
            with self.subTest(fit=fit, dimensions=dimensions):
                contract = scene()
                contract["frame"].update(width=dimensions[0], height=dimensions[1])
                contract["cameras"][0]["sensor_fit"] = fit
                self.assertEqual(self.check(contract)["subjects"][0]["viewport_bounds"], bounds)

    def test_only_declared_limits_and_role_specific_zones_get_verdicts(self):
        contract = scene()
        subject = contract["subjects"][0]
        subject["keys"][0]["bbox_max"][0] = 3
        contract["subjects"] += [{**subject, "name": "caption", "role": "title"},
                                 {**subject, "name": "stage", "role": "support"}]
        contract["safe_zones"] = {"title": 0.9}
        contract["limits"] = {"focal_mm": [50, 50]}
        report = self.check(contract, 1)
        hero, title, support = report["subjects"]
        self.assertEqual(hero["viewport_bounds"][2], 1.25)
        self.assertEqual(hero["checks"], {})
        self.assertEqual(support["checks"], {})
        self.assertEqual(title["checks"], {"safe_zones.title": {"limit": 0.9, "verdict": "FAIL"}})
        self.assertEqual(report["cameras"][0]["checks"], {"focal_mm": {"limit": [50, 50], "verdict": "PASS"}})
        del contract["safe_zones"]
        self.check(contract)

    def test_frame_and_off_frame_samples_interpolate_and_measure_corner_and_center_speed(self):
        contract = scene()
        camera = contract["cameras"][0]
        camera["keys"].append({"t": 1, "position": [1, 0, 0], "target": [1, 0, -1]})
        contract["subjects"][0]["keys"] = [
            {"t": 0, "bbox_min": [0, 0, -4], "bbox_max": [0, 0, -4]},
            {"t": 0.75, "bbox_min": [0, 0, -4], "bbox_max": [3, 0, -4]},
            {"t": 1, "bbox_min": [1, 0, -4], "bbox_max": [1, 0, -4]},
        ]
        contract["limits"] = {"max_screen_speed": 1}
        report = self.check(contract, 1)
        self.assertEqual(report["samples"], 4)
        prop = report["subjects"][0]
        self.assertEqual(prop["viewport_bounds"], [0.3125, 0.5, 1.0625, 0.5])
        self.assertEqual(prop["corner_screen_speed"], 2.25)
        self.assertEqual(prop["center_screen_speed"], 0.75)
        self.assertEqual(prop["checks"]["max_screen_speed"]["verdict"], "FAIL")

    def test_pitch_and_action_limits_apply_with_a_vertical_z_up_camera(self):
        contract = scene()
        contract["up"] = "Z"
        contract["cameras"][0]["keys"][0]["target"] = [0, 0, -1]
        contract["limits"] = {"pitch_deg": [-80, 0]}
        contract["safe_zones"] = {"action": 0.5}
        report = self.check(contract, 1)
        self.assertEqual(report["cameras"][0]["pitch_deg"], [-90, -90])
        self.assertEqual(report["cameras"][0]["checks"]["pitch_deg"]["verdict"], "FAIL")
        self.assertEqual(report["subjects"][0]["checks"]["safe_zones.action"]["verdict"], "PASS")

    def test_camera_plane_corners_are_counted_and_excluded_from_projection(self):
        contract = scene()
        subject = contract["subjects"][0]
        subject["keys"][0].update(bbox_min=[-1, -1, -4], bbox_max=[1, 1, 0])
        prop = self.check(contract)["subjects"][0]
        self.assertEqual(prop["behind_camera"], 4)
        self.assertEqual(prop["first_behind_camera_t"], 0)
        self.assertEqual(prop["viewport_bounds"], [0.25, 0, 0.75, 1])
        self.assertEqual(prop["checks"], {})
        contract["safe_zones"] = {"action": 1.0}
        self.assertEqual(
            self.check(contract, 1)["subjects"][0]["checks"]["safe_zones.action"]["verdict"],
            "FAIL",
        )
        subject["role"] = "title"
        self.assertEqual(self.check(contract)["subjects"][0]["checks"], {})
        contract["safe_zones"] = {"action": 1.0, "title": 1.0}
        self.assertEqual(
            self.check(contract, 1)["subjects"][0]["checks"]["safe_zones.title"]["verdict"],
            "FAIL",
        )
        subject["role"] = "support"
        subject["keys"][0]["bbox_min"][2] = 0
        prop = self.check(contract)["subjects"][0]
        self.assertEqual(prop["behind_camera"], 8)
        self.assertIsNone(prop["viewport_bounds"])

    def test_single_camera_fallback_and_multi_camera_validation(self):
        contract = scene()
        del contract["subjects"][0]["camera"]
        self.assertEqual(self.check(contract)["subjects"][0]["camera"], "camera")
        contract["subjects"][0]["camera"] = None
        self.assertEqual(self.check(contract)["subjects"][0]["camera"], "camera")
        contract["cameras"].append({**contract["cameras"][0], "name": "wide"})
        self.assertIn("must reference a named camera", self.check(contract, 2)["error"])

    def test_zenith_preserves_right_axis_and_rejects_near_coincident_look(self):
        contract = scene()
        contract["frame"]["fps"] = 2
        contract["cameras"][0]["keys"] = [
            {"t": 0, "position": [0, 5, -1], "target": [0, 0, 0]},
            {"t": 0.5, "position": [0, 5, 0], "target": [0, 0, 0]},
            {"t": 1, "position": [0, 5, 1e-12], "target": [0, 0, 0]},
        ]
        contract["subjects"][0]["keys"] = [{"t": 0, "bbox_min": [1, 0, 0], "bbox_max": [1, 0, 0]}]
        bounds = self.check(contract)["subjects"][0]["viewport_bounds"]
        self.assertLess(bounds[2], 0.5)

        initial_y_zenith = scene()
        initial_y_zenith["cameras"][0]["keys"] = [{"t": 0, "position": [0, 5, 0], "target": [0, 0, 0]}]
        initial_y_zenith["subjects"][0]["keys"] = [{"t": 0, "bbox_min": [1, 0, 0], "bbox_max": [1, 0, 0]}]
        self.assertLess(self.check(initial_y_zenith)["subjects"][0]["viewport_bounds"][2], 0.5)

        degenerate = scene()
        degenerate["cameras"][0]["keys"] = [{"t": 0, "position": [0, 0, 0], "target": [0, 0, 1e-12]}]
        self.assertIn("coincide at t=0", self.check(degenerate, 2)["error"])

    def test_malformed_schema_and_degenerate_interpolation_are_invalid(self):
        self.assertEqual(self.run_cli("{")[0], 2)
        contract = scene()
        contract["limits"] = {"max_speed": 1}
        self.assertIn("max_speed", self.check(contract, 2)["error"])
        del contract["limits"]
        keys = contract["cameras"][0]["keys"]
        keys.append({"t": 1, "position": [0, 0, 0], "target": [0, 0, 1]})
        self.assertIn("coincide at t=0.5", self.check(contract, 2)["error"])

    def test_file_argument(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scene.json"
            path.write_text(json.dumps(scene()), encoding="utf-8")
            code, report = self.run_cli("", str(path))
        self.assertEqual((code, report["samples"]), (0, 1))


if __name__ == "__main__":
    unittest.main()
