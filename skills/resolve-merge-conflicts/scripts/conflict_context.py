#!/usr/bin/env python3
"""Inspect Git merge conflicts, hunks, stages, and clean state."""

import argparse, difflib, errno, json, os, re, stat, subprocess, sys
from pathlib import Path

S_RE, B_RE, M_RE, E_RE = (re.compile(p) for p in (r"^<{7}(?: (.*))?$", r"^\|{7}(?: (.*))?$", r"^={7}$", r"^>{7}(?: (.*))?$"))
NF = getattr(os, "O_NOFOLLOW", 0)
DF, FF = os.O_RDONLY | os.O_DIRECTORY | NF, os.O_RDONLY | NF | getattr(os, "O_NONBLOCK", 0)
KINDS = {(1, 2, 3): "both_modified", (2, 3): "add_add", (1, 2): "modify_delete:deleted_by_them",
         (1, 3): "modify_delete:deleted_by_us", (2,): "added_by_us", (3,): "added_by_them", (1,): "deleted_by_both"}
STAGES = {1: "base", 2: "ours", 3: "theirs"}

class CliError(Exception):
  """Error mapped to exit code 2."""

def _git(repo, args, check=True):
  try: p = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, shell=False, check=False)
  except OSError as e: raise CliError(str(e)) from e
  if check and p.returncode: raise CliError(p.stderr.decode("utf-8", "replace").strip() or f"git {p.returncode}")
  return p

def _resolve_repo(arg):
  if not arg or "\x00" in arg: raise CliError(repr(arg))
  raw = Path(arg)
  if raw.is_symlink() or not raw.is_dir(): raise CliError(arg)
  ar = Path(os.path.abspath(raw))
  if _git(ar, ["rev-parse", "--is-inside-work-tree"], False).stdout.strip() != b"true": raise CliError(arg)
  try: return Path(_git(ar, ["rev-parse", "--show-toplevel"]).stdout.decode("utf-8", "surrogateescape").rstrip("\r\n")).resolve(strict=True), ar
  except OSError as e: raise CliError(str(e)) from e

def _val_file(root, ar, arg):
  if not arg or "\x00" in arg: raise CliError(repr(arg))
  raw = Path(arg)
  if arg == "." or arg.endswith(("/", "\\")) or ".." in raw.parts or not raw.parts or raw.is_symlink(): raise CliError(arg)
  ar_res = ar.resolve()
  if raw.is_absolute():
    af = Path(os.path.abspath(raw))
    b = root if af.is_relative_to(root) else (ar if ar_res == root and af.is_relative_to(ar) else None)
    if b is None or not (rel := af.relative_to(b)).parts: raise CliError(arg)
  elif ar_res != root and (s := ar_res / raw).is_relative_to(root) and os.path.lexists(s):
    rel = s.relative_to(root)
  else: rel = raw
  cur = root
  for p in rel.parts:
    if (cur := cur / p).is_symlink(): raise CliError(arg)
  res = (root / rel).resolve(strict=False)
  if cur.is_dir() or not res.is_relative_to(root) or res == root: raise CliError(arg)
  return rel.as_posix()

def _safe(s): return s.encode("utf-8", "replace").decode("utf-8")

def _lines(s):
  return [] if not s else (n[:-1] if (n := s.replace("\r\n", "\n").replace("\r", "\n")).endswith("\n") else n).split("\n")

def _unmerged(root):
  res = {}
  for rec in _git(root, ["ls-files", "-u", "-z", "--"]).stdout.split(b"\x00"):
    if rec:
      mb, sep, pb = rec.partition(b"\t")
      pts = mb.decode("ascii", "replace").split()
      if not sep or len(pts) != 3: raise CliError("bad ls-files")
      res.setdefault(os.fsdecode(pb), {})[int(pts[2])] = pts[0]
  return res

def _detect_op(root, has_u):
  p = _git(root, ["rev-parse", "--git-dir"], False)
  if p.returncode: return "stash_or_index" if has_u else "none"
  g = Path(os.path.join(root, p.stdout.decode("utf-8", "surrogateescape").rstrip("\r\n")))
  for l, ks in (("rebase", ("rebase-merge", "rebase-apply", "REBASE_HEAD")), ("merge", ("MERGE_HEAD",)),
                ("cherry-pick", ("CHERRY_PICK_HEAD",)), ("revert", ("REVERT_HEAD",))):
    if any((g / k).exists() for k in ks): return l
  return "stash_or_index" if has_u else "none"

def _read_wt(root, rel):
  parts = Path(rel).parts
  if not parts or ".." in parts: return False, "", b""
  dfd = ffd = -1
  try:
    try:
      dfd = os.open(root, DF)
      for p in parts[:-1]: nxt = os.open(p, DF, dir_fd=dfd); os.close(dfd); dfd = nxt
      ffd = os.open(parts[-1], FF, dir_fd=dfd)
      if not stat.S_ISREG(os.fstat(ffd).st_mode): return True, "special", b""
      with os.fdopen(ffd, "rb") as fh: ffd = -1; return True, "", fh.read()
    except OSError as e: return (True, "symlink", b"") if e.errno == errno.ELOOP else (False, "", b"")
  finally: ffd >= 0 and os.close(ffd); dfd >= 0 and os.close(dfd)

def _diff(a, b, la, lb, ctx, cap):
  raw = list(difflib.unified_diff(a, b, fromfile=la, tofile=lb, n=ctx, lineterm=""))
  return raw[:cap], max(0, len(raw) - cap)

def _parse_hunks(lines, ctx, cap):
  hs, i, n = [], 0, len(lines)
  while i < n:
    if not (ms := S_RE.match(lines[i])): i += 1; continue
    si, ol, bl, tl, o, b, t, st, ei = i, ms[1] or "", None, "", [], None, [], "ours", None
    i += 1
    while i < n:
      ln = lines[i]
      if st == "ours" and (mb := B_RE.match(ln)): st, bl, b = "base", mb[1] or "", []
      elif st in ("ours", "base") and M_RE.match(ln): st = "theirs"
      elif st == "theirs" and (me := E_RE.match(ln)): tl, ei, i = me[1] or "", i, i + 1; break
      else: (o if st == "ours" else (b if st == "base" else t)).append(ln)
      i += 1
    dl, tr = _diff(o, t, ol or "ours", tl or "theirs", ctx, cap)
    hs.append({"index": len(hs) + 1, "start_line": si + 1, "end_line": n if ei is None else ei + 1,
               "ours_label": ol, "base_label": bl, "theirs_label": tl, "ours": o, "base": b, "theirs": t,
               "context_before": lines[max(0, si - ctx):si], "context_after": [] if ei is None else lines[ei + 1:min(n, ei + 1 + ctx)],
               "unified_diff": dl, "diff_truncated_lines": tr, "malformed": ei is None})
  return hs

def _fallback(root, rp, meta, ex, wb, ctx, cap):
  sts = sorted(meta)
  blobs = {s: p.stdout for s in sts if (p := _git(root, ["show", f":{s}:{rp}"], False)).returncode == 0}
  if (ex and b"\x00" in wb) or any(b"\x00" in b for b in blobs.values()):
    st = {str(s): {"label": STAGES[s], "size": len(blobs[s]) if s in blobs else None} for s in sts}
    return True, {"binary": True, "stages": st, "worktree_size": len(wb) if ex else None}
  dec = {s: _lines(blobs.get(s, b"").decode("utf-8", "replace")) for s in sts}
  prev = {str(s): {"label": STAGES[s], "total_lines": len(ls), "lines": ls[:cap], "truncated_lines": max(0, len(ls) - cap)} for s, ls in dec.items()}
  dl, tr, pair = [], 0, None
  for sa, sb in ((2, 3), (1, 2), (1, 3)):
    if sa in dec and sb in dec:
      la, lb = STAGES[sa], STAGES[sb]; pair, (dl, tr) = [la, lb], _diff(dec[sa], dec[sb], la, lb, ctx, cap); break
  else:
    if ex and len(dec) == 1:
      o = next(iter(dec)); lb = STAGES[o]
      pair, (dl, tr) = [lb, "worktree"], _diff(dec[o], _lines(wb.decode("utf-8", "replace")), lb, "worktree", ctx, cap)
  return False, {"binary": False, "stages": prev, "unified_diff": dl, "diff_truncated_lines": tr, "diff_pair": pair}

def _inspect(root, rp, meta, ctx, cap, det):
  st = sorted(meta)
  k, _, d = (KINDS.get(tuple(st), "unmerged") if st else "markers_only").partition(":")
  ex, skind, wb = _read_wt(root, rp)
  sym = (skind == "symlink") or ("120000" in meta.values())
  blk = sym or bool(skind)
  is_b = (not blk) and ex and (b"\x00" in wb)
  hs = _parse_hunks(_lines(wb.decode("utf-8", "replace")), ctx, cap) if (not blk and ex and not is_b) else []
  fb = None
  if not blk and st:
    if det and (is_b or not hs): is_b, fb = _fallback(root, rp, meta, ex, wb, ctx, cap)
    elif not det and not ex and not is_b:
      is_b = any(b"\x00" in _git(root, ["show", f":{s}:{rp}"], False).stdout for s in st)
  if not blk and not st and not hs: k = d = "clean"
  rec = {"path": _safe(rp), "kind": k, "detail": d or k, "stages": st, "binary": is_b, "symlink": sym,
         "worktree_exists": ex, "hunk_count": len(hs), "marker_style": ("diff3" if any(h["base"] is not None for h in hs) else "2way") if hs else "none"}
  if det: rec["hunks"], rec["index_fallback"] = hs, fb
  return rec

def _check_clean(root, extra):
  unm = _unmerged(root); up = sorted(_safe(p) for p in unm)
  cands = set(unm) | ({extra} if extra else set())
  for fl in ([], ["--cached"]):
    cands.update(os.fsdecode(c) for c in _git(root, ["diff", *fl, "--name-only", "-z", "--"]).stdout.split(b"\x00") if c)
  chk, hits = [], []
  for rp in sorted(cands):
    ex, skind, raw = _read_wt(root, rp)
    if ex and not skind and b"\x00" not in raw:
      chk.append(_safe(rp)); in_blk = False
      for n, ln in enumerate(_lines(raw.decode("utf-8", "replace")), 1):
        if S_RE.match(ln): in_blk = True; hits.append({"path": _safe(rp), "line": n, "marker": ln})
        elif E_RE.match(ln): in_blk = False; hits.append({"path": _safe(rp), "line": n, "marker": ln})
        elif in_blk and (B_RE.match(ln) or M_RE.match(ln)): hits.append({"path": _safe(rp), "line": n, "marker": ln})
  return {"repo_root": _safe(str(root)), "clean": (not up and not hits), "unmerged_paths": up, "marker_hits": hits, "checked_files": chk}

def _fmt(res, det):
  out = [f"Repo: {res['repo_root']} op={res['operation']}"]
  for it in res["files"]:
    sts = ",".join(map(str, it["stages"])) or "none"
    sh = "symlink" if it["symlink"] else ("binary" if it["binary"] else f"hunks={it['hunk_count']}({it['marker_style']})")
    out.append(f"{'File' if det else '-'}: {it['path']} [{it['kind']}] stages={sts} {sh}")
    if not det or it["symlink"]: continue
    fb = it.get("index_fallback")
    if it["binary"]: out.append(f"  binary {(fb or {}).get('stages', {})}"); continue
    for h in it["hunks"]:
      out.append(f"Hunk {h['index']} L{h['start_line']}-{h['end_line']}:")
      for k in ("context_before", "ours", "base", "theirs", "context_after", "unified_diff"):
        if h[k]: out.extend([f"  {k}:", *(f"    {v}" for v in h[k])])
      if h["diff_truncated_lines"]: out.append(f"  ... ({h['diff_truncated_lines']} truncated)")
    if fb and not fb["binary"]:
      for k, v in fb["stages"].items():
        out.extend([f"  stage {k} ({v['label']}):", *(f"    {x}" for x in v["lines"])])
        if v["truncated_lines"]: out.append(f"  ... ({v['truncated_lines']} truncated)")
      if fb["unified_diff"]:
        out.extend(["  diff:", *(f"    {x}" for x in fb["unified_diff"])])
        if fb["diff_truncated_lines"]: out.append(f"  ... ({fb['diff_truncated_lines']} truncated)")
  return "\n".join(out)

def main(argv=None):
  """CLI entry point."""
  p = argparse.ArgumentParser()
  for a in ("--repo", "--file"): p.add_argument(a, default="." if a == "--repo" else None)
  for a in ("--all", "--json", "--check-clean"): p.add_argument(a, action="store_true")
  for a, d in (("--context", 3), ("--max-lines", 60)): p.add_argument(a, type=int, default=d)
  a = p.parse_args(argv)
  try:
    if a.context < 0 or a.max_lines < 1 or (a.file is not None and a.all): raise CliError("bad args")
    root, ar = _resolve_repo(a.repo)
    tgt = _val_file(root, ar, a.file) if a.file is not None else None
    if a.check_clean:
      r = _check_clean(root, tgt)
      print(json.dumps(r) if a.json else ("Clean" if r["clean"] else f"Unclean: {r}"))
      return 0 if r["clean"] else 1
    unm, det = _unmerged(root), (a.all or tgt is not None)
    if tgt:
      m = unm.get(tgt, {})
      if "120000" in m.values() or (not m and not _read_wt(root, tgt)[0]): raise CliError(tgt)
      tgts = [(tgt, m)]
    else: tgts = [(k, unm[k]) for k in sorted(unm)]
    items = [_inspect(root, k, m, a.context, a.max_lines, det) for k, m in tgts]
    pl = {"repo_root": _safe(str(root)), "operation": _detect_op(root, bool(unm)), "files": items,
          **({"context_lines": a.context, "max_lines": a.max_lines} if det else {"unmerged_count": len(items)})}
    print(json.dumps(pl) if a.json else _fmt(pl, det))
    return 0
  except CliError as e: print(f"Error: {e}", file=sys.stderr); return 2

if __name__ == "__main__": sys.exit(main())
