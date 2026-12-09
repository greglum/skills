"""Planted-defect stdlib tests for png_decode.py and check_pixel_contrast.py."""

from __future__ import annotations

import contextlib
import io
import json
import os
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import tracemalloc
import unittest
import zlib

SCRIPTS = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPTS))
import check_pixel_contrast as cpc
import png_decode as pd


def _chunk(ctype: bytes, body: bytes) -> bytes:
    crc = zlib.crc32(ctype + body) & 0xFFFFFFFF
    return struct.pack(">I", len(body)) + ctype + body + struct.pack(">I", crc)


def _test_paeth(a: int, b: int, c: int) -> int:
    pred = a + b - c
    da, db, dc = abs(pred - a), abs(pred - b), abs(pred - c)
    return a if (da <= db and da <= dc) else (b if db <= dc else c)


def _encode_png(
    width: int, height: int, pixels: bytes, *, color_type: int = 2, filter_type: int = 0,
    interlace: int = 0, extra_chunks: list[tuple[bytes, bytes]] | None = None,
) -> bytes:
    spp = {0: 1, 2: 3, 4: 2, 6: 4}[color_type]
    stride = width * spp
    raw_rows = bytearray()
    for y in range(height):
        row = pixels[y * stride:(y + 1) * stride]
        prev = pixels[(y - 1) * stride:y * stride] if y > 0 else b"\x00" * stride
        raw_rows.append(filter_type)
        if filter_type == 0:
            raw_rows.extend(row)
        elif filter_type == 1:
            raw_rows.extend((row[i] - (row[i - spp] if i >= spp else 0)) & 0xFF for i in range(stride))
        elif filter_type == 2:
            raw_rows.extend((row[i] - prev[i]) & 0xFF for i in range(stride))
        elif filter_type == 3:
            raw_rows.extend((row[i] - (((row[i - spp] if i >= spp else 0) + prev[i]) >> 1)) & 0xFF for i in range(stride))
        elif filter_type == 4:
            raw_rows.extend((row[i] - _test_paeth(row[i - spp] if i >= spp else 0, prev[i], prev[i - spp] if i >= spp else 0)) & 0xFF for i in range(stride))
        else:
            raise ValueError(filter_type)
    ihdr = struct.pack(">IIBBBBB", width, height, 8, color_type, 0, 0, interlace)
    extras = b"".join(_chunk(ct, bd) for ct, bd in (extra_chunks or []))
    return b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr) + extras + _chunk(b"IDAT", zlib.compress(bytes(raw_rows))) + _chunk(b"IEND", b"")


def _paint_rect(buf: bytearray, w: int, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    r, g, b, a = rgba
    for y in range(y0, y1):
        for x in range(x0, x1):
            i = (y * w + x) * 4
            buf[i], buf[i + 1], buf[i + 2], buf[i + 3] = r, g, b, a


def _run_silent(argv: list[str]) -> tuple[int, dict]:
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc = cpc.main(argv)
    return rc, json.loads(buf.getvalue())


class PixelContrastTests(unittest.TestCase):
    def test_png_decoder_filters_profiles_and_malformed_chunks(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            w, h = 16, 12
            rgb = bytearray()
            expected_rgba = bytearray()
            for y in range(h):
                for x in range(w):
                    r, g, b = (x * 13 + y * 7) & 0xFF, (y * 19) & 0xFF, (x * 5 + 40) & 0xFF
                    rgb.extend((r, g, b))
                    expected_rgba.extend((r, g, b, 255))
            for flt in (0, 1, 2, 3, 4):
                p = t / f"flt_{flt}.png"
                p.write_bytes(_encode_png(w, h, bytes(rgb), color_type=2, filter_type=flt))
                dw, dh, has_a, decoded = pd.decode_png(p)
                self.assertEqual((dw, dh, has_a), (w, h, False))
                self.assertEqual(decoded, expected_rgba)

            linear_gray = t / "linear_gama.png"
            linear_gray.write_bytes(_encode_png(8, 8, b"\x80" * 64, color_type=0, extra_chunks=[(b"gAMA", struct.pack(">I", 100000))]))
            rc_gama, _ = _run_silent(["contrast", str(linear_gray), "--region", "T|#FFFFFF|0,0,8,8", "--min-ratio", "3.0"])
            self.assertEqual(rc_gama, 2)

            iccp_png = t / "iccp.png"
            iccp_png.write_bytes(_encode_png(8, 8, b"\x00\x00\x00" * 64, color_type=2, extra_chunks=[(b"iCCP", b"p3\x00\x00" + zlib.compress(b"x"))]))
            rc_iccp, _ = _run_silent(["contrast", str(iccp_png), "--region", "T|#FFFFFF|0,0,8,8"])
            self.assertEqual(rc_iccp, 2)

            srgb_png = t / "srgb.png"
            srgb_png.write_bytes(_encode_png(8, 8, b"\x00\x00\x00" * 64, color_type=2, extra_chunks=[(b"sRGB", b"\x00")]))
            rc_srgb, _ = _run_silent(["contrast", str(srgb_png), "--region", "T|#FFFFFF|0,0,8,8"])
            self.assertEqual(rc_srgb, 0)

            ihdr_small = struct.pack(">IIBBBBB", 2, 2, 8, 2, 0, 0, 0)
            bomb = t / "bomb.png"
            bomb.write_bytes(b"\x89PNG\r\n\x1a\n" + _chunk(b"IHDR", ihdr_small) + _chunk(b"IDAT", zlib.compress(b"\x00" * 10000)) + _chunk(b"IEND", b""))
            with self.assertRaisesRegex(ValueError, "exceeds expected"):
                pd.decode_png(bomb)

            valid_idat = zlib.compress(b"\x00" + b"\x00" * 6 + b"\x00" + b"\x00" * 6)
            for name, body, msg in (
                ("gama_near.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)) + _chunk(b"gAMA", struct.pack(">I", 43500)) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x80" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "non-sRGB PNG gamma"),
                ("chrm_bad.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + _chunk(b"cHRM", struct.pack(">8I", 31270, 32900, 68000, 32000, 26500, 69000, 15000, 6000)) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x00\x00\x00" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "non-sRGB PNG chromaticity"),
                ("iccp_srgb.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + _chunk(b"sRGB", b"\x00") + _chunk(b"iCCP", b"p3\x00\x00" + zlib.compress(b"x")) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x00\x00\x00" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "ICC PNG color profile"),
                ("cicp_pq.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + _chunk(b"sRGB", b"\x00") + _chunk(b"cICP", struct.pack(">BBBB", 9, 16, 0, 1)) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x00\x00\x00" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "cICP"),
                ("cicp_dup.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + _chunk(b"cICP", struct.pack(">BBBB", 9, 16, 0, 1)) + _chunk(b"cICP", struct.pack(">BBBB", 1, 13, 0, 1)) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x00\x00\x00" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "cICP"),
                ("gama_dup.png", _chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 0, 0, 0, 0)) + _chunk(b"gAMA", struct.pack(">I", 45455)) + _chunk(b"gAMA", struct.pack(">I", 45455)) + _chunk(b"IDAT", zlib.compress(b"".join(b"\x00" + b"\x80" * 8 for _ in range(8)))) + _chunk(b"IEND", b""), "duplicate PNG gAMA"),
                ("dup.png", _chunk(b"IHDR", ihdr_small) + _chunk(b"IHDR", ihdr_small) + _chunk(b"IDAT", valid_idat) + _chunk(b"IEND", b""), "duplicate"),
                ("split.png", _chunk(b"IHDR", ihdr_small) + _chunk(b"IDAT", valid_idat[:4]) + _chunk(b"tEXt", b"k\x00v") + _chunk(b"IDAT", valid_idat[4:]) + _chunk(b"IEND", b""), "non-contiguous"),
                ("iend.png", _chunk(b"IHDR", ihdr_small) + _chunk(b"IDAT", valid_idat) + _chunk(b"IEND", b"x"), "non-empty PNG IEND"),
                ("trns.png", _chunk(b"IHDR", ihdr_small) + _chunk(b"tRNS", b"\x00\x00\x00\x00\x00\x00") + _chunk(b"IDAT", valid_idat) + _chunk(b"IEND", b""), "tRNS"),
                ("crit.png", _chunk(b"IHDR", ihdr_small) + _chunk(b"XCRP", b"abc") + _chunk(b"IDAT", valid_idat) + _chunk(b"IEND", b""), "unsupported critical"),
            ):
                p = t / name
                p.write_bytes(b"\x89PNG\r\n\x1a\n" + body)
                with self.assertRaisesRegex(ValueError, msg):
                    pd.decode_png(p)

            cicp_srgb = t / "cicp_srgb.png"
            cicp_srgb.write_bytes(_encode_png(8, 8, b"\x00\x00\x00" * 64, color_type=2, extra_chunks=[(b"cICP", struct.pack(">BBBB", 1, 13, 0, 1))]))
            self.assertEqual(_run_silent(["contrast", str(cicp_srgb), "--region", "T|#FFFFFF|0,0,8,8"])[0], 0)

    def test_min_ratio_subcell_ambiguity_units_scale_and_backdrop(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            w, h = 100, 40
            stripe_1px = bytearray(b"\x00\x00\x00" * (w * h))
            for y in range(h):
                i = (y * w + 50) * 3
                stripe_1px[i], stripe_1px[i + 1], stripe_1px[i + 2] = 255, 255, 255
                j = (y * w + 80) * 3
                stripe_1px[j], stripe_1px[j + 1], stripe_1px[j + 2] = 175, 175, 175
            s1_png = t / "stripe1px.png"
            s1_png.write_bytes(_encode_png(w, h, bytes(stripe_1px), color_type=2))
            rep_s1 = cpc.check_pixel_contrast(s1_png, [{"label": "Two stripes", "color": "#FFFFFF", "x0": 0, "y0": 0, "x1": w, "y1": h}])
            self.assertEqual(rep_s1["status"], "PASS")
            self.assertEqual(rep_s1["results"][0]["min_ratio"], 1.0)
            self.assertEqual(rep_s1["results"][0]["min_ratio_xy"][0], 50)
            self.assertEqual(rep_s1["results"][0]["below_required_px"], 2 * h)
            self.assertTrue(rep_s1["results"][0]["min_ratio_below_required"])
            self.assertIn("min_ratio_warning", rep_s1["results"][0])
            rc_strict, _ = _run_silent(["contrast", str(s1_png), "--region", f"Thin|#FFFFFF|0,0,{w},{h}", "--strict-min"])
            self.assertEqual(rc_strict, 1)

            sub_ambig = bytearray(b"\x00\x00\x00" * (90 * 40))
            for y in range(20):
                for x in range(11):
                    i = (y * 90 + x) * 3
                    sub_ambig[i], sub_ambig[i + 1], sub_ambig[i + 2] = 255, 255, 255
            sub_png = t / "sub_ambig.png"
            sub_png.write_bytes(_encode_png(90, 40, bytes(sub_ambig), color_type=2))
            rep_sub = cpc.check_pixel_contrast(sub_png, [{"label": "Subcell hot", "color": "#FFFFFF", "x0": 0, "y0": 0, "x1": 90, "y1": 40}], screen_composite=True)
            self.assertEqual(rep_sub["status"], "FAIL")
            self.assertTrue(any("subcell_r0_c0" in r for r in rep_sub["results"][0]["reasons"]))

            hidpi = bytearray(b"\x00\x00\x00" * (40 * 40))
            for y in range(20, 40):
                for x in range(20, 40):
                    i = (y * 40 + x) * 3
                    hidpi[i], hidpi[i + 1], hidpi[i + 2] = 255, 255, 255
            hidpi[0], hidpi[1], hidpi[2] = 255, 255, 255
            hidpi_png = t / "hidpi.png"
            hidpi_png.write_bytes(_encode_png(40, 40, bytes(hidpi), color_type=2))
            rc_px1, rep_px1 = _run_silent(["contrast", str(hidpi_png), "--region", "1px|#FFFFFF|0,0,1,1"])
            self.assertEqual(rc_px1, 1)
            self.assertEqual(rep_px1["results"][0]["box_px"], [0, 0, 1, 1])
            rc_norm, rep_norm = _run_silent(["contrast", str(hidpi_png), "--units", "norm", "--region", "All|#FFFFFF|0,0,1,1"])
            self.assertEqual(rep_norm["results"][0]["box_px"], [0, 0, 40, 40])
            self.assertEqual(rc_norm, 1)
            rc_2x, _ = _run_silent(["contrast", str(hidpi_png), "--scale", "2", "--region", "Quad2|#FFFFFF|10,10,20,20"])
            self.assertEqual(rc_2x, 1)
            box_tr = t / "box_tr.json"
            box_tr.write_text(json.dumps({
                "boxes": [{"label": "PerBox", "color": "#FFFFFF", "x0": 15, "y0": 15, "x1": 20, "y1": 20, "scale": 2, "cropX": 5, "cropY": 5}]
            }), encoding="utf-8")
            rc_box_tr, rep_box_tr = _run_silent(["contrast", str(hidpi_png), "--boxes", str(box_tr), "--strict-min"])
            self.assertEqual(rc_box_tr, 1)
            self.assertEqual(rep_box_tr["results"][0]["box_px"], [20, 20, 30, 30])

            ten_px = t / "ten.png"
            ten_px.write_bytes(_encode_png(10, 10, b"\x00\x00\x00" * 100, color_type=2))
            self.assertEqual(_run_silent(["contrast", str(ten_px), "--region", "Over|#FFFFFF|0,0,20,10", "--strict-min"])[0], 2)

            rgba_clear = t / "clear.png"
            rgba_clear.write_bytes(_encode_png(20, 20, b"\x00\x00\x00\x00" * 400, color_type=6))
            rc_no_bd, _ = _run_silent(["contrast", str(rgba_clear), "--region", "T|#FFFFFF|0,0,20,20"])
            self.assertEqual(rc_no_bd, 2)
            rc_white_bd, _ = _run_silent(["contrast", str(rgba_clear), "--backdrop", "#FFFFFF", "--region", "T|#FFFFFF|0,0,20,20"])
            self.assertEqual(rc_white_bd, 1)
            rc_black_bd, _ = _run_silent(["contrast", str(rgba_clear), "--backdrop", "#000000", "--region", "T|#FFFFFF|0,0,20,20"])
            self.assertEqual(rc_black_bd, 0)

    def test_horizon_thresholds_busy_toggle_validation_and_memory(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            slate = t / "slate.png"
            slate.write_bytes(_encode_png(100, 60, b"\x58\x62\x70" * (100 * 60), color_type=2))
            self.assertEqual(cpc.check_pixel_contrast(slate, [{"label": "18.66px bold", "color": "#FFFFFF", "fontSize": 18.66, "fontWeight": "bold", "x": 10, "y": 10, "w": 80, "h": 40}])["results"][0]["required_ratio"], 4.5)
            self.assertEqual(cpc.check_pixel_contrast(slate, [{"label": "18.67px 699.6", "color": "#FFFFFF", "fontSize": 18.67, "fontWeight": 699.6, "x": 10, "y": 10, "w": 80, "h": 40}])["results"][0]["required_ratio"], 4.5)
            self.assertEqual(cpc.check_pixel_contrast(slate, [{"label": "19px 400", "color": "rgba(255, 255, 255, 0.72)", "fontSize": 19, "fontWeight": "normal", "x": 10, "y": 10, "w": 80, "h": 40}])["status"], "FAIL")
            self.assertEqual(cpc.check_pixel_contrast(slate, [{"label": "19px 700", "color": "rgba(255, 255, 255, 0.72)", "fontSize": 19, "fontWeight": "bold", "x": 10, "y": 10, "w": 80, "h": 40}])["status"], "PASS")
            rc_rel, _ = _run_silent(["contrast", str(slate), "--region", "Bolder|#FFFFFF|10,10,90,50|19|bolder"])
            self.assertEqual(rc_rel, 2)

            bw = bytearray()
            for y in range(40):
                for x in range(64):
                    bw.extend((245, 245, 245) if ((x // 4) + (y // 4)) % 2 == 0 else (120, 120, 120))
            bw_png = t / "bw.png"
            bw_png.write_bytes(_encode_png(64, 40, bytes(bw), color_type=2))
            self.assertEqual(cpc.check_pixel_contrast(bw_png, [{"label": "Off", "color": "#000000", "fontSize": 64, "fontWeight": 700, "x0": 4, "y0": 4, "x1": 60, "y1": 36, "allowBusyBg": False}])["status"], "FAIL")
            self.assertEqual(cpc.check_pixel_contrast(bw_png, [{"label": "On", "color": "#000000", "fontSize": 64, "fontWeight": 700, "x0": 4, "y0": 4, "x1": 60, "y1": 36, "allowBusyBg": True}])["status"], "PASS")

            for bad in ("Off|#FFFFFF|200,200,220,220", "Rev|#FFFFFF|50,50,10,10"):
                rc_bad, _ = _run_silent(["contrast", str(slate), "--region", bad])
                self.assertEqual(rc_bad, 2)

            dup = t / "dup.json"
            dup.write_text('{"boxes":[{"label":"a","color":"#fff","x0":0,"y0":0,"x1":10,"y1":10,"color":"#000"}]}', encoding="utf-8")
            self.assertEqual(_run_silent(["contrast", str(slate), "--boxes", str(dup)])[0], 2)
            sb = t / "sb.json"
            sb.write_text('{"boxes":[{"label":"a","color":"#fff","x0":0,"y0":0,"x1":10,"y1":10,"allowBusyBg":"false"}]}', encoding="utf-8")
            self.assertEqual(_run_silent(["contrast", str(slate), "--boxes", str(sb)])[0], 2)

            big_w, big_h = 1280, 720
            big_rgba = bytearray(b"\x10\x14\x20\xFF" * (big_w * big_h))
            tracemalloc.start()
            try:
                _ = cpc._sample_patch(big_rgba, big_w, 0, 0, big_w, big_h, (255, 255, 255), 1.0, 1.0, None, True)
                _, peak = tracemalloc.get_traced_memory()
            finally:
                tracemalloc.stop()
            self.assertLess(peak, 8 * 1024 * 1024)

    def test_alpha_requires_edge_contact_and_100pct_opaque_wipe_bands(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            w, h = 100, 60
            inset = bytearray(w * h * 4)
            _paint_rect(inset, w, 1, 1, w - 1, h - 1, (40, 80, 120, 255))
            inset_png = t / "inset.png"
            inset_png.write_bytes(_encode_png(w, h, bytes(inset), color_type=6))
            rep_inset = cpc.inspect_alpha_bounds(inset_png)
            self.assertTrue(rep_inset["floating_island"])
            self.assertEqual(rep_inset["edge_contact"], [])

            holed = bytearray(w * h * 4)
            _paint_rect(holed, w, 0, 5, w, h, (25, 25, 30, 255))
            holed_png = t / "holed.png"
            holed_png.write_bytes(_encode_png(w, h, bytes(holed), color_type=6))
            self.assertEqual(cpc.inspect_alpha_bounds(holed_png)["opaque_wipe_x_bands_pct"], [])

            near_opaque = bytearray(w * h * 4)
            _paint_rect(near_opaque, w, 0, 0, w, h, (25, 25, 30, 255))
            near_opaque[10 * 4 + 3] = 254
            near_png = t / "near_opaque.png"
            near_png.write_bytes(_encode_png(w, h, bytes(near_opaque), color_type=6))
            self.assertEqual(cpc.inspect_alpha_bounds(near_png)["opaque_wipe_x_bands_pct"], [[0.0, 10.0], [11.0, 100.0]])

            split = bytearray(w * h * 4)
            _paint_rect(split, w, 35, 0, 36, h, (25, 25, 30, 255))
            _paint_rect(split, w, 70, 0, 100, h, (25, 25, 30, 255))
            split_png = t / "split_bars.png"
            split_png.write_bytes(_encode_png(w, h, bytes(split), color_type=6))
            rep_split = cpc.inspect_alpha_bounds(split_png)
            self.assertEqual(rep_split["opaque_wipe_x_bands_pct"], [[35.0, 36.0], [70.0, 100.0]])
            self.assertEqual(rep_split["widest_opaque_wipe_x_band_pct"], [70.0, 100.0])

    def test_cli_atomic_write_symlinks_and_fifo_guard(self):
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            png = t / "img.png"
            png.write_bytes(_encode_png(40, 30, b"\x00\x00\x00" * (40 * 30), color_type=2))
            real_dir = t / "real_dir"
            real_dir.mkdir()
            sym_dir = t / "sym_dir"
            sym_dir.symlink_to(real_dir)
            secret = t / "victim.json"
            secret.write_text("keep", encoding="utf-8")
            sym_out = t / "sym_out.json"
            sym_out.symlink_to(secret)
            out = t / "out.json"
            aborted = t / "aborted.json"
            cli = str(SCRIPTS / "check_pixel_contrast.py")

            def _boom():
                raise OSError("disk full")

            with self.assertRaises(OSError):
                pd.write_text_safe(aborted, "{}", force=False, _before_publish=_boom)
            self.assertFalse(aborted.exists())
            self.assertEqual([p.name for p in t.glob(".aborted*")], [])

            r_ok = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(png), "--region", "Title|#FFFFFF|4,4,36,26", "--out", str(out)], capture_output=True, text=True, check=False)
            self.assertEqual(r_ok.returncode, 0, r_ok.stderr)
            r_clobber = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(png), "--region", "Title|#FFFFFF|4,4,36,26", "--out", str(out)], capture_output=True, text=True, check=False)
            self.assertEqual(r_clobber.returncode, 1)
            r_force_reg = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(png), "--region", "Title|#FFFFFF|4,4,36,26", "--out", str(out), "--force"], capture_output=True, text=True, check=False)
            self.assertEqual(r_force_reg.returncode, 0, r_force_reg.stderr)

            r_force_sym = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(png), "--region", "Title|#FFFFFF|4,4,36,26", "--out", str(sym_out), "--force"], capture_output=True, text=True, check=False)
            self.assertEqual(r_force_sym.returncode, 2)
            self.assertEqual(secret.read_text(encoding="utf-8"), "keep")

            r_sym_dir = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(png), "--region", "Title|#FFFFFF|4,4,36,26", "--out", str(sym_dir / "nested.json")], capture_output=True, text=True, check=False)
            self.assertEqual(r_sym_dir.returncode, 2)
            self.assertFalse((real_dir / "nested.json").exists())

            if hasattr(os, "mkfifo"):
                fifo = t / "pipe.png"
                os.mkfifo(str(fifo))
                r_fifo = subprocess.run([sys.executable, "-B", "-I", cli, "contrast", str(fifo), "--region", "Title|#FFFFFF|4,4,36,26"], capture_output=True, text=True, timeout=5, check=False)
                self.assertEqual(r_fifo.returncode, 2)


if __name__ == "__main__":
    unittest.main()
