#!/usr/bin/env python3
"""Measure pre-render framing from a schema 1 scene contract."""

import argparse
from bisect import bisect_left
from itertools import product
import json
import math
from pathlib import Path
import sys


UP = {"Y": (0, 1, 0), "Z": (0, 0, 1)}
ROLES = {"hero": "action", "title": "title", "support": None}


def fields(value, label, required=(), optional=()):
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be an object")
    missing = set(required) - value.keys()
    extra = value.keys() - set(required) - set(optional)
    if missing or extra:
        raise ValueError(f"{label}: missing {sorted(missing)}, unexpected {sorted(extra)}")


def number(value, label, minimum=-math.inf, maximum=math.inf, *, positive=False):
    if (type(value) not in (int, float) or not math.isfinite(value)
            or not minimum <= value <= maximum or (positive and value <= 0)):
        raise ValueError(f"{label} must be a finite number in the allowed range")


def vector(value, size, label):
    if not isinstance(value, list) or len(value) != size:
        raise ValueError(f"{label} must be an array of {size} numbers")
    for component in value:
        number(component, label)


def validate_tracks(tracks, collection, track_fields, key_fields, optional_fields=()):
    if not isinstance(tracks, list):
        raise ValueError(f"{collection} must be an array")
    names = set()
    for index, track in enumerate(tracks):
        label = f"{collection}[{index}]"
        fields(track, label, ("name", "keys", *track_fields), optional_fields)
        name, keys = track["name"], track["keys"]
        if not isinstance(name, str) or not name.strip() or name in names:
            raise ValueError(f"{label}.name must be a unique non-empty string")
        names.add(name)
        if not isinstance(keys, list) or not keys:
            raise ValueError(f"{label}.keys must be a non-empty array")
        last = -math.inf
        for key_index, key in enumerate(keys):
            key_label = f"{label}.keys[{key_index}]"
            fields(key, key_label, ("t", *key_fields))
            number(key["t"], f"{key_label}.t", 0)
            if key["t"] <= last:
                raise ValueError(f"{key_label}.t must be strictly increasing")
            last = key["t"]
            for field in key_fields:
                vector(key[field], 3, f"{key_label}.{field}")
            if "bbox_min" in key and any(a > b for a, b in zip(key["bbox_min"], key["bbox_max"])):
                raise ValueError(f"{key_label} has reversed bounds")
    return names


def validate(contract):
    fields(contract, "contract", ("schema", "frame", "up", "cameras", "subjects"),
           ("safe_zones", "limits"))
    if type(contract["schema"]) is not int or contract["schema"] != 1:
        raise ValueError("schema must be 1")
    if contract["up"] not in ("Y", "Z"):
        raise ValueError("up must be Y or Z")
    frame = contract["frame"]
    fields(frame, "frame", ("width", "height", "fps"))
    for axis in ("width", "height"):
        if type(frame[axis]) is not int or frame[axis] <= 0:
            raise ValueError(f"frame.{axis} must be a positive integer")
        number(frame[axis], f"frame.{axis}")
    number(frame["fps"], "frame.fps", positive=True)
    safe_zones = contract.get("safe_zones", {})
    fields(safe_zones, "safe_zones", optional=("action", "title"))
    for zone, value in safe_zones.items():
        number(value, f"safe_zones.{zone}", maximum=1, positive=True)
    limits = contract.get("limits", {})
    fields(limits, "limits", optional=("pitch_deg", "focal_mm", "max_screen_speed"))
    for metric, value in limits.items():
        label = f"limits.{metric}"
        if metric == "max_screen_speed":
            number(value, label, 0)
        else:
            vector(value, 2, label)
            if value[0] > value[1]:
                raise ValueError(f"{label} must be ordered [min, max]")
    camera_names = validate_tracks(contract["cameras"], "cameras",
                                   ("focal_mm", "sensor_mm", "sensor_fit"), ("position", "target"))
    if not camera_names:
        raise ValueError("cameras must contain at least one camera")
    for camera in contract["cameras"]:
        for field in ("focal_mm", "sensor_mm"):
            number(camera[field], f"camera {camera['name']}.{field}", positive=True)
        if camera["sensor_fit"] not in ("AUTO", "HORIZONTAL", "VERTICAL"):
            raise ValueError(f"camera {camera['name']} has an invalid sensor_fit")
    validate_tracks(contract["subjects"], "subjects", ("role",), ("bbox_min", "bbox_max"), ("camera",))
    default_camera = next(iter(camera_names)) if len(camera_names) == 1 else None
    for subject in contract["subjects"]:
        if subject["role"] not in tuple(ROLES):
            raise ValueError(f"subject {subject['name']} has an invalid role")
        camera = subject.get("camera")
        if camera is None:
            if default_camera is None:
                raise ValueError(f"subject {subject['name']} must reference a named camera")
        elif not isinstance(camera, str) or camera not in camera_names:
            raise ValueError(f"subject {subject['name']} must reference a named camera")


def sample_times(tracks, fps):
    authored = sorted({0, *(key["t"] for track in tracks for key in track["keys"])})
    index = 0
    for frame in range(math.floor(authored[-1] * fps) + 1):
        t = frame / fps
        tolerance = 4 * math.ulp(t)
        while index < len(authored) and authored[index] < t - tolerance:
            yield authored[index]
            index += 1
        if index == len(authored) or abs(authored[index] - t) > tolerance:
            yield t
    yield from authored[index:]


def interpolate(keys, t, *names):
    index = bisect_left(keys, t, key=lambda key: key["t"])
    after = keys[min(index, len(keys) - 1)]
    if index == 0 or t >= after["t"]:
        return tuple(after[name] for name in names)
    before = keys[index - 1]
    weight = (t - before["t"]) / (after["t"] - before["t"])
    return tuple(tuple(a + (b - a) * weight for a, b in zip(before[name], after[name]))
                 for name in names)


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    x, y, z = a
    u, v, w = b
    return y * w - z * v, z * u - x * w, x * v - y * u


def camera_pose(camera, t, up, previous_right=None):
    position, target = interpolate(camera["keys"], t, "position", "target")
    look = tuple(b - a for a, b in zip(position, target))
    length = math.hypot(*look)
    if length <= 1e-9:
        raise ValueError(f"camera {camera['name']} position and target coincide at t={t}")
    forward = tuple(component / length for component in look)
    lateral = cross(forward, up)
    horizontal = math.hypot(*lateral)
    if horizontal <= 1e-9:
        if previous_right is not None:
            along = dot(previous_right, forward)
            orth = tuple(r - along * f for r, f in zip(previous_right, forward))
            orth_len = math.hypot(*orth)
            if orth_len > 1e-9:
                right = tuple(component / orth_len for component in orth)
            else:
                previous_right = None
        if previous_right is None:
            fallback = (0, 0, 1) if up == (0, 1, 0) else (0, 1, 0)
            axis = cross(forward, fallback)
            axis_len = math.hypot(*axis)
            right = tuple(component / axis_len for component in axis)
    else:
        right = tuple(component / horizontal for component in lateral)
    pitch = math.degrees(math.atan2(dot(forward, up), horizontal))
    return (position, forward, right, cross(right, forward)), pitch


def projection_scale(camera, aspect):
    scale = camera["focal_mm"] / camera["sensor_mm"]
    fit = camera["sensor_fit"]
    if fit == "HORIZONTAL" or (fit == "AUTO" and aspect > 1):
        return scale, scale * aspect
    return scale / aspect, scale


def project(point, pose, scale):
    position, forward, right, up = pose
    relative = tuple(a - b for a, b in zip(point, position))
    depth = dot(relative, forward)
    if depth <= 0:
        return None
    return (0.5 + dot(relative, right) / depth * scale[0],
            0.5 - dot(relative, up) / depth * scale[1])


def measure_subject(subject, t, pose, scale, report, previous):
    lower, upper = interpolate(subject["keys"], t, "bbox_min", "bbox_max")
    corners = [project(point, pose, scale) for point in product(*zip(lower, upper))]
    center = project(tuple(a * 0.5 + b * 0.5 for a, b in zip(lower, upper)), pose, scale)
    visible = [point for point in corners if point is not None]
    behind = len(corners) - len(visible)
    if behind:
        if not report["behind_camera"]:
            report["first_behind_camera_t"] = t
        report["behind_camera"] += behind
    if visible:
        x, y = zip(*visible)
        left, top, right, bottom = min(x), min(y), max(x), max(y)
        prior = report["viewport_bounds"]
        if prior is not None:
            left, top = min(left, prior[0]), min(top, prior[1])
            right, bottom = max(right, prior[2]), max(bottom, prior[3])
        report["viewport_bounds"] = [left, top, right, bottom]
    if previous is not None:
        last_t, last_corners, last_center = previous
        for metric, pairs in (("corner_screen_speed", zip(last_corners, corners)),
                              ("center_screen_speed", [(last_center, center)])):
            speeds = [math.dist(a, b) / (t - last_t) for a, b in pairs
                      if a is not None and b is not None]
            if speeds:
                report[metric] = max(report[metric] or 0, *speeds)
    return t, corners, center


def record_check(report, name, limit, passed):
    report["checks"][name] = {"limit": limit, "verdict": "PASS" if passed else "FAIL"}


def summarize(contract):
    cameras, subjects = contract["cameras"], contract["subjects"]
    limits, safe_zones = contract.get("limits", {}), contract.get("safe_zones", {})
    frame = contract["frame"]
    scales = {camera["name"]: projection_scale(camera, frame["width"] / frame["height"])
              for camera in cameras}
    camera_reports = {camera["name"]: {"name": camera["name"], "focal_mm": camera["focal_mm"],
                                       "pitch_deg": [90, -90], "checks": {}} for camera in cameras}
    subject_reports = [{"name": subject["name"], "role": subject["role"],
                        "camera": cameras[0]["name"] if subject.get("camera") is None else subject["camera"],
                        "viewport_bounds": None, "behind_camera": 0, "first_behind_camera_t": None,
                        "checks": {}, "corner_screen_speed": None, "center_screen_speed": None}
                       for subject in subjects]
    previous = {}
    previous_right = {}
    for samples, t in enumerate(sample_times([*cameras, *subjects], frame["fps"]), 1):
        poses = {}
        for camera in cameras:
            name = camera["name"]
            poses[name], pitch = camera_pose(camera, t, UP[contract["up"]], previous_right.get(name))
            previous_right[name] = poses[name][2]
            low, high = camera_reports[name]["pitch_deg"]
            camera_reports[name]["pitch_deg"] = [min(low, pitch), max(high, pitch)]
        for subject, report in zip(subjects, subject_reports):
            camera, name = report["camera"], subject["name"]
            previous[name] = measure_subject(subject, t, poses[camera], scales[camera], report,
                                             previous.get(name))

    for report in camera_reports.values():
        for metric in ("pitch_deg", "focal_mm"):
            if metric in limits:
                lower, upper = limits[metric]
                values = report[metric] if metric == "pitch_deg" else [report[metric]]
                record_check(report, metric, limits[metric], all(lower <= v <= upper for v in values))
    for report in subject_reports:
        zone = ROLES[report["role"]]
        bounds = report["viewport_bounds"]
        fraction = 2 * max(abs(value - 0.5) for value in bounds) if bounds is not None else None
        report["required_safe_fraction"] = fraction
        if zone in safe_zones:
            limit = safe_zones[zone]
            inside = (fraction is not None and
                      (fraction <= limit or math.isclose(fraction, limit, rel_tol=1e-12)))
            record_check(report, f"safe_zones.{zone}", limit, inside and not report["behind_camera"])
        speeds = [report[metric] for metric in ("corner_screen_speed", "center_screen_speed")
                  if report[metric] is not None]
        speed = report["max_screen_speed"] = max(speeds, default=None)
        if "max_screen_speed" in limits and speed is not None:
            limit = limits["max_screen_speed"]
            record_check(report, "max_screen_speed", limit, speed <= limit)
    failed = any(check["verdict"] == "FAIL"
                 for report in (*camera_reports.values(), *subject_reports)
                 for check in report["checks"].values())
    return {"schema": 1, "status": "FAIL" if failed else "PASS", "samples": samples,
            "cameras": list(camera_reports.values()), "subjects": subject_reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("contract", nargs="?", default="-", help="JSON path or '-' for stdin")
    args = parser.parse_args()
    try:
        source = sys.stdin.read() if args.contract == "-" else Path(args.contract).read_text(encoding="utf-8")
        contract = json.loads(source)
        validate(contract)
        report = summarize(contract)
        output = json.dumps(report, allow_nan=False)
    except (OSError, ValueError, OverflowError, RecursionError) as error:
        print(json.dumps({"status": "INVALID", "error": str(error)}))
        return 2
    print(output)
    return int(report["status"] == "FAIL")


if __name__ == "__main__":
    raise SystemExit(main())
