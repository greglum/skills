#!/usr/bin/env python3
"""Scan codebases, verify A/B parity, and track migration ledgers."""

from __future__ import annotations

import argparse, csv, importlib.util, io, json, math, os, re, shlex, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path

MAX_I = 5
SKIPS = {".git", "target", "node_modules", "__pycache__", ".venv", "venv", "build", "dist"}
STAGES = ("legacy_baseline", "safe_rust", "soa_simd", "pgo_lto", "pgo_fallback_native")
C_EXT = set(".c .h .cc .cpp .cxx .hpp .hh .hxx".split())
F_EXT = set(".f .for .f77 .f90 .f95 .f03 .f08".split())
L_EXT = {".py": "python", ".java": "java", ".sh": "shell", ".bash": "shell", ".rs": "rust"}
CMT = {"c_cpp": "//", "java": "//", "rust": "//", "fortran": "!"}
_rc = re.compile
R_RES = (
    ("forbid_unsafe_attr", _rc(r"#!\s*\[\s*forbid\s*\(\s*unsafe_code\s*\)\s*\]")),
    ("unsafe_blocks", _rc(r"\bunsafe\s*(?:\{|\bfn\b|\bimpl\b|\btrait\b)")),
    ("unwrap_expect_calls", _rc(r"\.(?:unwrap|expect)\s*\(")),
    ("panic_macros", _rc(r"\b(?:panic|unreachable|unimplemented|todo)!\s*\(")),
    ("raw_pointer_decl", _rc(r"\*(?:const|mut)\b")),
)
C_RES = (
    ("raw_pointer_decl", _rc(r"\b(?:void|char|short|int|long|float|double|size_t|u?int\d+_t|[A-Za-z_]\w*_t)\s*\*+\s*[A-Za-z_]")),
    ("manual_alloc", _rc(r"\b(?:malloc|calloc|realloc|free|aligned_alloc)\s*\(|\b(?:new|delete)\b(?:\s*\[)?")),
    ("unsafe_c_string", _rc(r"\b(?:strcpy|strcat|sprintf|vsprintf|gets|scanf|sscanf)\s*\(")),
    ("memcpy_ops", _rc(r"\b(?:memcpy|memmove|memset)\s*\(")),
)


class UsageError(Exception):
    """Invalid path, option, or input."""


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _fin(v: float, gt0: bool, lbl: str) -> None:
    if math.isnan(v) or math.isinf(v) or (v <= 0.0 if gt0 else v < 0.0):
        raise UsageError(f"bad {lbl}")


def _vp(raw: str, kind: str, lbl: str) -> Path:
    if not raw or "\x00" in raw: raise UsageError(f"bad {lbl}")
    p = Path(raw)
    if kind == "out":
        if (os.path.lexists(p) and p.is_symlink()) or (p.exists() and p.is_dir()): raise UsageError(f"bad {lbl}")
        return p
    if p.is_symlink() or not p.exists() or (kind == "dir" and not p.is_dir()) or (kind == "file" and not p.is_file()):
        raise UsageError(f"bad {lbl}")
    try: return p.resolve(strict=True)
    except OSError as e: raise UsageError(str(e)) from e


def _ws(path: Path, txt: str) -> None:
    if os.path.lexists(path) and path.is_symlink(): raise UsageError("symlink")
    tmp = path.parent / f".{path.name}.{os.urandom(6).hex()}.tmp"
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o644)
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f: f.write(txt)
            os.replace(tmp, path)
        except BaseException:
            if tmp.exists(): tmp.unlink(missing_ok=True)
            raise
    except OSError as e: raise UsageError(f"write failed: {e}") from e


def _rj(path: Path, lbl: str) -> dict:
    try: o = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as e: raise UsageError(f"bad {lbl}: {e}") from e
    if not isinstance(o, dict): raise UsageError(f"{lbl} not dict")
    return o


def scan_directory(root: Path, phase: str, max_loc: int, strict: bool) -> dict:
    files = nbloc = max_f = max_d = skip = leg = 0
    langs, over, hz = {}, [], {k: 0 for k, _ in R_RES + C_RES[1:]}
    for ds, dns, fns in os.walk(root, followlinks=False):
        dp, od = Path(ds), list(dns)
        dns[:] = [d for d in sorted(od) if d not in SKIPS and not (dp / d).is_symlink()]
        skip += sum(1 for d in od if d not in SKIPS and (dp / d).is_symlink())
        for fn in sorted(fns):
            fp = dp / fn
            if fp.is_symlink(): skip += 1; continue
            suf = fp.suffix.lower()
            lg = "c_cpp" if suf in C_EXT else ("fortran" if suf in F_EXT else L_EXT.get(suf))
            if lg is None or (phase == "after" and lg != "rust"): continue
            try: res = fp.resolve(strict=True)
            except OSError: continue
            if not res.is_relative_to(root) or not res.is_file(): skip += 1; continue
            fl = dpth = 0
            for ln in res.read_text(encoding="utf-8", errors="replace").splitlines():
                st = ln.strip()
                if not st: continue
                fl += 1
                cp = CMT.get(lg)
                if (cp and st.startswith(cp)) or (lg in ("python", "shell") and st.startswith("#") and not st.startswith("#![")): continue
                if lg in ("c_cpp", "java", "rust"): cur = dpth + st.count("{"); dpth = max(0, cur - st.count("}"))
                else: cur = (len(ln) - len(ln.lstrip(" "))) // (4 if lg == "python" else 2)
                max_d = max(max_d, cur)
                for k, rx in (R_RES if lg == "rust" else (C_RES if lg == "c_cpp" else ())):
                    hits = len(rx.findall(st))
                    hz[k] += hits
                    if lg == "c_cpp": leg += hits
            files, nbloc, max_f = files + 1, nbloc + fl, max(max_f, fl)
            langs[lg] = langs.get(lg, 0) + 1
            if fl > max_loc: over.append({"file": res.relative_to(root).as_posix(), "loc": fl})
    fok = hz["forbid_unsafe_attr"] > 0
    viols, warns = [], []
    if phase == "after":
        if not files: viols.append("no_rust_source_files")
        else:
            if not fok: viols.append("missing_forbid_unsafe_code")
            if hz["unsafe_blocks"]: viols.append(f"unsafe_blocks_detected:{hz['unsafe_blocks']}")
            if over: viols.append(f"files_exceed_max_loc:{len(over)}")
            for k in ("unwrap_expect_calls", "panic_macros"):
                if hz[k]: (viols if strict else warns).append(f"{k}:{hz[k]}")
        st = "fail" if viols else "pass"
    else:
        if strict and over: viols.append(f"files_exceed_max_loc:{len(over)}")
        if strict and leg: viols.append(f"legacy_hazards:{leg}")
        st = "fail" if viols else "recorded"
    return {"phase": phase, "files_scanned": files, "languages": langs, "non_blank_loc": nbloc, "max_file_loc": max_f, "max_nesting_depth": max_d, "files_over_max_loc": over, "skipped_symlinks": skip, "forbid_unsafe_code": fok, "hazards": hz, "total_legacy_hazards": leg, "violations": viols, "warnings": warns, "status": st}


def _num(t: str) -> int | float | None:
    s = t.strip()
    if not s or "_" in s: return None
    if re.fullmatch(r"[+-]?\d+", s):
        try: return int(s)
        except ValueError: return None
    try: return float(s)
    except ValueError: return None


class _P:
    def __init__(self, at: float | None, rt: float | None, an: bool) -> None:
        self.at, self.rt, self.an, self.it, self.mm, self.ma, self.mr, self.sp = at, rt, an, 0, 0, 0.0, 0.0, []

    def fail(self, loc: str, rsn: str, det: str = "") -> None:
        self.mm += 1
        if len(self.sp) < 25: self.sp.append({"location": loc, "reason": rsn, **({"detail": det} if det else {})})

    def num(self, loc: str, a: int | float, b: int | float) -> None:
        self.it += 1
        if (isinstance(a, float) and not math.isfinite(a)) or (isinstance(b, float) and not math.isfinite(b)):
            if not self.an: self.fail(loc, "non_finite_value")
            elif not (isinstance(a, float) and isinstance(b, float) and ((math.isnan(a) and math.isnan(b)) or (math.isinf(a) and math.isinf(b) and a == b))):
                self.fail(loc, "nan_inf_mismatch")
            return
        if type(a) is int and type(b) is int:
            ae: int | float = abs(a - b)
            den = max(abs(a), abs(b))
            re_ = 0.0 if ae == 0 else max(sys.float_info.min, ae / den if den <= 10**300 else (ae * 10**300 // den) / 1e300)
            try: aef = float(ae)
            except OverflowError: aef = 1.7e308
            self.ma, self.mr = max(self.ma, aef), max(self.mr, re_)
        elif (type(a) is int or type(b) is int) and abs((iv := a if type(a) is int else b) - (fi := int(fv := float(b if type(a) is int else a)))) <= 2**53 and abs(fv) <= 10**300:
            ae = abs(float(iv - fi) - (fv - fi))
            den_f = max(abs(fv), abs(float(iv)))
            re_ = 0.0 if ae == 0.0 else (ae / den_f if den_f > 0.0 else float("inf"))
            aef = 1.7e308 if math.isinf(ae) else ae
            self.ma, self.mr = max(self.ma, aef), max(self.mr, re_)
        else:
            try: fa, fb = float(a), float(b)
            except OverflowError:
                self.ma, self.mr = max(self.ma, 1.7e308), max(self.mr, 1.0)
                self.fail(loc, "abs_tolerance_exceeded", "int_float_overflow")
                return
            ae = abs(fa - fb)
            den_f = max(abs(fa), abs(fb))
            re_ = 0.0 if ae == 0.0 else (ae / den_f if den_f > 0.0 else float("inf"))
            aef = 1.7e308 if math.isinf(ae) else ae
            self.ma, self.mr = max(self.ma, aef), max(self.mr, re_)
        if self.at is not None and self.rt is not None:
            if ae > self.at and re_ > self.rt: self.fail(loc, "tolerance_exceeded", f"abs={aef:.6g},rel={re_:.6g}")
        elif self.at is not None and ae > self.at: self.fail(loc, "abs_tolerance_exceeded", f"{aef:.6g}")
        elif self.rt is not None and re_ > self.rt: self.fail(loc, "rel_tolerance_exceeded", f"{re_:.6g}")


def _cmp_j(st: _P, loc: str, a: object, b: object) -> None:
    if isinstance(a, bool) or isinstance(b, bool):
        st.it += 1
        if type(a) is not type(b) or a != b: st.fail(loc, "type_or_bool_mismatch")
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)): st.num(loc, a, b)
    elif type(a) is not type(b): st.it += 1; st.fail(loc, "type_mismatch")
    elif isinstance(a, dict):
        if set(a) != set(b): st.fail(loc, "schema_mismatch")
        for k in sorted(set(a) & set(b)): _cmp_j(st, f"{loc}.{k}", a[k], b[k])
    elif isinstance(a, list):
        if len(a) != len(b): st.fail(loc, "shape_mismatch")
        for i in range(min(len(a), len(b))): _cmp_j(st, f"{loc}[{i}]", a[i], b[i])
    else:
        st.it += 1
        if a != b: st.fail(loc, "value_mismatch")


def _cmp_rows(st: _P, r1: list[list[str]], r2: list[list[str]], kind: str) -> None:
    if len(r1) != len(r2): st.fail(kind, "shape_mismatch")
    for r, (ra, rb) in enumerate(zip(r1, r2)):
        if len(ra) != len(rb): st.fail(f"{kind}[{r}]", "shape_mismatch"); continue
        for c, (ta, tb) in enumerate(zip(ra, rb)):
            loc, fa, fb = f"{kind}[{r}][{c}]", _num(ta), _num(tb)
            if fa is not None and fb is not None: st.num(loc, fa, fb); continue
            if (fa is None) != (fb is None): st.it += 1; st.fail(loc, "type_mismatch"); continue
            if "=" in ta and "=" in tb:
                ka, va = ta.split("=", 1); kb, vb = tb.split("=", 1)
                if ka == kb and (fva := _num(va)) is not None and (fvb := _num(vb)) is not None:
                    st.num(loc, fva, fvb); continue
            st.it += 1
            if ta != tb: st.fail(loc, "text_mismatch")


def _mj(s: str, container_only: bool = False) -> tuple[bool, object]:
    if container_only and not s.lstrip().startswith(("{", "[")): return False, None
    try: return True, json.loads(s)
    except ValueError: return False, None


def run_parity(a: argparse.Namespace) -> tuple[dict, int]:
    fm, cm = bool(a.legacy or a.rust), bool(a.legacy_cmd or a.rust_cmd)
    if fm == cm or (fm and not (a.legacy and a.rust)) or (cm and not (a.legacy_cmd and a.rust_cmd)):
        raise UsageError("need file pair or cmd pair")
    if cm and not a.exec: raise UsageError("--exec required")
    at, rt = a.max_abs_error, a.max_rel_error
    if at is None and rt is None: at = 1e-9
    _fin(a.timeout, True, "timeout")
    if at is not None: _fin(at, False, "max-abs-error")
    if rt is not None: _fin(rt, False, "max-rel-error")
    lsuf = rsuf = ""
    if fm:
        lp, rp = _vp(a.legacy, "file", "legacy"), _vp(a.rust, "file", "rust")
        lsuf, rsuf = lp.suffix.lower(), rp.suffix.lower()
        lt, rtx = lp.read_text(encoding="utf-8", errors="replace"), rp.read_text(encoding="utf-8", errors="replace")
        lx, rx = a.legacy_exit, a.rust_exit
    else:
        outs = []
        for lbl, cmd in (("legacy", a.legacy_cmd), ("rust", a.rust_cmd)):
            try:
                av = shlex.split(cmd)
                if not av: raise UsageError(f"empty {lbl}")
                p = subprocess.run(av, capture_output=True, text=True, timeout=a.timeout, check=False, shell=False)
                outs.append((p.returncode, p.stdout))
            except (ValueError, OSError, subprocess.SubprocessError) as e: raise UsageError(f"{lbl}: {e}") from e
        (lx, lt), (rx, rtx) = outs
    st = _P(at, rt, a.allow_nan)
    if lx != rx: st.fail("process", "exit_code_mismatch", f"{lx}!={rx}")
    fmt = a.format
    if fmt in ("auto", "json"):
        (ok1, j1), (ok2, j2) = _mj(lt, fmt == "auto"), _mj(rtx, fmt == "auto")
        if ok1 and ok2: fmt = "json"; _cmp_j(st, "root", j1, j2)
        elif fmt == "json" or ok1 != ok2: fmt = "json"; st.fail("root", "invalid_json" if ok1 == ok2 else "format_mismatch")
        else: fmt = "csv" if ".csv" in (lsuf, rsuf) else "text"
    if fmt == "csv": _cmp_rows(st, [[c.strip() for c in r] for r in csv.reader(io.StringIO(lt))], [[c.strip() for c in r] for r in csv.reader(io.StringIO(rtx))], "csv")
    elif fmt == "text": _cmp_rows(st, [ln.split() for ln in lt.splitlines()], [ln.split() for ln in rtx.splitlines()], "line")
    ok = st.mm == 0
    return {"status": "pass" if ok else "fail", "format": fmt, "legacy_exit": lx, "rust_exit": rx, "items_compared": st.it, "total_mismatches": st.mm, "max_abs_error_observed": st.ma, "max_rel_error_observed": st.mr, "max_abs_error_limit": at, "max_rel_error_limit": rt, "mismatches": st.sp}, (0 if ok else 1)


def run_ledger(a: argparse.Namespace) -> tuple[dict, int]:
    sp = importlib.util.spec_from_file_location("migration_ledger", Path(__file__).with_name("migration_ledger.py"))
    assert sp and sp.loader
    mod = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(mod)
    return mod.run_ledger(a, sys.modules[__name__])


def _cfg(sp: argparse.ArgumentParser, *specs: str) -> None:
    for it in specs:
        if it.endswith("?"): sp.add_argument(f"--{it[:-1]}", action="store_true"); continue
        kw: dict = {}
        if "=" in it: it, kw["default"] = it.split("=", 1)
        if "@" in it: it, ch = it.split("@", 1); kw["choices"] = tuple(ch.split(","))
        if ":" in it:
            it, tp = it.split(":", 1)
            fn = int if tp == "i" else float
            kw["type"] = fn
            if "default" in kw: kw["default"] = fn(kw["default"])
        if it.endswith("!"): it, kw["required"] = it[:-1], True
        sp.add_argument(f"--{it}", **kw)


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Rust migration CLI.")
    sub = p.add_subparsers(dest="command", required=True)
    _cfg(sub.add_parser("scan"), "dir!", "phase!@before,after", "max-loc:i=400", "strict?", "json-out")
    _cfg(sub.add_parser("parity"), "legacy", "rust", "legacy-cmd", "rust-cmd", "exec?", "timeout:f=60.0", "legacy-exit:i=0", "rust-exit:i=0", "format@auto,json,csv,text=auto", "max-abs-error:f", "max-rel-error:f", "allow-nan?", "json-out")
    ls = sub.add_parser("ledger").add_subparsers(dest="ledger_cmd", required=True)
    _cfg(ls.add_parser("init"), "out!", "project!", "legacy-lang!")
    _cfg(ls.add_parser("record-scan"), "ledger!", "phase!@before,after", "scan-json", "dir", "max-loc:i=400")
    _cfg(ls.add_parser("record-benchmark"), "ledger!", f"stage!@{','.join(STAGES)}", "wall-time-ms!:f", "peak-rss-mb:f", "label", "notes")
    _cfg(ls.add_parser("record-iteration"), "ledger!", "kind!@test,parity", "iteration!:i", "passed!:i", "failed!:i", "total:i", "clippy-warnings:i", "max-abs-error:f", "summary", "fix")
    _cfg(ls.add_parser("summary"), "ledger!", "html")
    return p


def main(argv: list[str] | None = None) -> int:
    a = build_parser().parse_args(argv)
    try:
        if a.command == "scan":
            if a.max_loc < 1: raise UsageError("bad --max-loc")
            res, code = scan_directory(_vp(a.dir, "dir", "directory"), a.phase, a.max_loc, a.strict), 0
            if res["status"] == "fail": code = 1
        elif a.command == "parity": res, code = run_parity(a)
        else: res, code = run_ledger(a)
        if a.command in ("scan", "parity") and a.json_out is not None: _ws(_vp(a.json_out, "out", "json"), json.dumps(res, indent=2) + "\n")
    except UsageError as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    print(json.dumps(res, indent=2))
    return code


if __name__ == "__main__":
    sys.exit(main())
