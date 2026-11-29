"""Safe non-blocking .dreams/ inspection and plan-file discovery."""

from __future__ import annotations

from datetime import date, datetime
import os
from pathlib import Path
import re
import secrets
import stat

from gather_gh import sanitize_line
from gather_git import CliError, git_exec, git_text

DREAM_FILE_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})(?:-(\d+))?\.md$")
NOFOLLOW = getattr(os, "O_NOFOLLOW", 0)
DIR_FLAGS = os.O_RDONLY | os.O_DIRECTORY | NOFOLLOW
FILE_FLAGS = os.O_RDONLY | NOFOLLOW | getattr(os, "O_NONBLOCK", 0)
PLAN_CANDIDATES = (
    "AGENTS.md",
    "CLAUDE.md",
    "TODO.md",
    "ROADMAP.md",
    "HANDOFF.md",
    "PLAN.md",
    "docs/ROADMAP.md",
    "docs/PLAN.md",
    "docs/TODO.md",
    "docs/HANDOFF.md",
)


def _read_regular_under(
    root: Path,
    rel_parts: tuple[str, ...],
    max_bytes: int = 262144,
) -> tuple[bytes, float] | None:
    """Walk rel_parts under root without following symlinks and read bounded bytes."""
    if not rel_parts:
        return None
    dfd = ffd = -1
    try:
        try:
            dfd = os.open(root, DIR_FLAGS)
            if not stat.S_ISDIR(os.fstat(dfd).st_mode):
                return None
            for part in rel_parts[:-1]:
                nxt = os.open(part, DIR_FLAGS, dir_fd=dfd)
                os.close(dfd)
                dfd = nxt
                if not stat.S_ISDIR(os.fstat(dfd).st_mode):
                    return None
            ffd = os.open(rel_parts[-1], FILE_FLAGS, dir_fd=dfd)
            st = os.fstat(ffd)
            if not stat.S_ISREG(st.st_mode):
                return None
            chunks: list[bytes] = []
            total = 0
            while total < max_bytes:
                chunk = os.read(ffd, min(65536, max_bytes - total))
                if not chunk:
                    break
                chunks.append(chunk)
                total += len(chunk)
            return b"".join(chunks), st.st_mtime
        except OSError:
            return None
    finally:
        if ffd >= 0:
            os.close(ffd)
        if dfd >= 0:
            os.close(dfd)


def _parse_written_iso(raw: str) -> str | None:
    text = sanitize_line(raw, 40)
    if not text or not re.fullmatch(r"\d{4}-\d{2}-\d{2}.*", text):
        return None
    norm = f"{text[:-1]}+00:00" if text[-1] in ("Z", "z") else text
    try:
        datetime.fromisoformat(norm)
    except ValueError:
        return None
    return norm


def _parse_dream_header(preview_lines: list[str]) -> dict:
    written, branch, head, fingerprint = None, None, None, None
    for line in preview_lines[:20]:
        if written is None:
            m_wr = re.search(r"\bWritten:\s*([^\n|]+)", line)
            if m_wr:
                written = _parse_written_iso(m_wr.group(1))
        if branch is None:
            m_br = re.search(r"\bBranch:\s*([^|\n]+)", line)
            if m_br:
                branch = sanitize_line(m_br.group(1), 80)
        if head is None:
            m_hd = re.search(r"\bHEAD:\s*([^|\n]+)", line)
            if m_hd:
                head = sanitize_line(m_hd.group(1), 24)
        if fingerprint is None:
            m_fp = re.search(r"\bFingerprint:\s*([A-Za-z0-9_-]+)", line)
            if m_fp:
                fingerprint = sanitize_line(m_fp.group(1), 32)
    return {"written": written, "branch": branch, "head": head, "fingerprint": fingerprint}


def _sanitize_dream_preview(lines: list[str]) -> tuple[str, bool]:
    out: list[str] = []
    truncated = len(lines) > 100
    char_count = 0
    for raw_line in lines[:100]:
        if raw_line.strip():
            clean = sanitize_line(raw_line, 200)
            if clean.startswith(("--- BEGIN PREVIOUS DREAM", "--- END PREVIOUS DREAM")):
                clean = f"> {clean}"
        else:
            clean = ""
        add_len = len(clean) + (1 if out else 0)
        if char_count + add_len > 6000:
            truncated = True
            break
        out.append(clean)
        char_count += add_len
    return "\n".join(out), truncated


def inspect_dreams(root: Path, is_git_repo: bool, night_date: str) -> dict:
    """Safely inspect .dreams/ state, git ignore status, and newest valid plan."""
    dreams_dir = root / ".dreams"
    warnings: list[str] = []
    dreams_dir_exists = os.path.lexists(dreams_dir)
    dreams_dir_safe = True

    if dreams_dir_exists:
        try:
            st_dir = os.lstat(dreams_dir)
        except OSError:
            st_dir = None
        if st_dir is None or not stat.S_ISDIR(st_dir.st_mode):
            return {
                "dreams_dir_exists": True,
                "dreams_dir_safe": False,
                "dreams_ignored_by_git": "unknown",
                "dreams_tracked": "unknown",
                "next_dream_filename": None,
                "previous_dream": None,
                "previous_dream_age_days": None,
                "warnings": ["refused symlinked or non-directory .dreams path"],
            }
        gi_path = dreams_dir / ".gitignore"
        if os.path.lexists(gi_path):
            try:
                st_gi = os.lstat(gi_path)
                if not stat.S_ISREG(st_gi.st_mode):
                    dreams_dir_safe = False
                    warnings.append("unsafe symlink or non-regular .dreams/.gitignore")
            except OSError:
                dreams_dir_safe = False
                warnings.append("unreadable .dreams/.gitignore")

    candidates: list[tuple[tuple[str, int, str], Path, str]] = []
    max_today_suffix = 0
    if dreams_dir_exists and dreams_dir_safe:
        try:
            entries = sorted(dreams_dir.iterdir(), key=lambda p: p.name)
        except OSError:
            entries = []
            dreams_dir_safe = False
            warnings.append("unreadable .dreams directory")
        for entry in entries:
            try:
                st_ent = os.lstat(entry)
            except OSError:
                continue
            match = DREAM_FILE_RE.match(entry.name)
            if not stat.S_ISREG(st_ent.st_mode):
                if match or entry.name.endswith(".md"):
                    dreams_dir_safe = False
                    warnings.append(
                        f"unsafe symlink or non-regular .dreams/{sanitize_line(entry.name, 60)}"
                    )
                continue
            if not match:
                continue
            date_part, suffix_str = match.group(1), match.group(2)
            try:
                date.fromisoformat(date_part)
            except ValueError:
                warnings.append(
                    f"ignored invalid-date dream file .dreams/{sanitize_line(entry.name, 40)}"
                )
                continue
            suffix_num = int(suffix_str or 0)
            if date_part == night_date:
                max_today_suffix = max(max_today_suffix, suffix_num if suffix_str else 1)
            if date_part > night_date:
                warnings.append(
                    f"ignored future-dated dream file .dreams/{sanitize_line(entry.name, 40)}"
                )
                continue
            candidates.append(((date_part, suffix_num, entry.name), entry, date_part))

    next_name = None
    if dreams_dir_safe:
        next_name = f"{night_date}.md" if max_today_suffix == 0 else f"{night_date}-{max_today_suffix + 1}.md"

    ignored = "n/a"
    tracked = "n/a"
    if is_git_repo:
        probe_name = next_name or f"{night_date}.md"
        rc_ign, _ = git_text(root, ["check-ignore", "-q", "--", f".dreams/{probe_name}"])
        ignored = "yes" if rc_ign == 0 else "no"
        proc_tr = git_exec(root, ["ls-files", "-z", "--", ".dreams"])
        has_tracked = proc_tr.returncode == 0 and bool(proc_tr.stdout.strip(b"\x00"))
        tracked = "yes" if has_tracked else "no"
        if has_tracked:
            warnings.append("tracked files found under .dreams/")

    if not candidates:
        return {
            "dreams_dir_exists": dreams_dir_exists,
            "dreams_dir_safe": dreams_dir_safe,
            "dreams_ignored_by_git": ignored,
            "dreams_tracked": tracked,
            "next_dream_filename": next_name,
            "previous_dream": None,
            "previous_dream_age_days": None,
            "warnings": warnings,
        }

    candidates.sort(key=lambda item: item[0], reverse=True)
    (_, _, _), newest, prev_date = candidates[0]
    read_res = _read_regular_under(root, (".dreams", newest.name), max_bytes=262144)
    if read_res is None:
        return {
            "dreams_dir_exists": dreams_dir_exists,
            "dreams_dir_safe": False,
            "dreams_ignored_by_git": ignored,
            "dreams_tracked": tracked,
            "next_dream_filename": None,
            "previous_dream": None,
            "previous_dream_age_days": None,
            "warnings": [*warnings, f"failed safe read of .dreams/{sanitize_line(newest.name, 40)}"],
        }

    raw_bytes, _ = read_res
    all_lines = raw_bytes.decode("utf-8", "replace").split("\n")
    preview, truncated = _sanitize_dream_preview(all_lines)
    header = _parse_dream_header(all_lines)
    age_days = (date.fromisoformat(night_date) - date.fromisoformat(prev_date)).days

    return {
        "dreams_dir_exists": True,
        "dreams_dir_safe": dreams_dir_safe,
        "dreams_ignored_by_git": ignored,
        "dreams_tracked": tracked,
        "next_dream_filename": next_name,
        "previous_dream": {
            "path": f".dreams/{newest.name}",
            "date": prev_date,
            "recorded_written": header["written"],
            "recorded_branch": header["branch"],
            "recorded_head": header["head"],
            "recorded_fingerprint": header["fingerprint"],
            "total_lines": len(all_lines),
            "truncated": truncated,
            "preview": preview,
        },
        "previous_dream_age_days": age_days,
        "warnings": warnings,
    }


def discover_plan_files(root: Path, tzinfo) -> list[dict]:
    """Read metadata for known plan and agent-guide files without following symlinks."""
    found: list[dict] = []
    for rel in PLAN_CANDIDATES:
        parts = tuple(rel.split("/"))
        res = _read_regular_under(root, parts, max_bytes=524288)
        if res is None:
            continue
        raw_bytes, mtime_ts = res
        mtime = datetime.fromtimestamp(mtime_ts).astimezone(tzinfo).date().isoformat()
        text = raw_bytes.decode("utf-8", "replace")
        found.append({"path": rel, "modified_date": mtime, "lines": len(text.splitlines())})
    return found


def _write_all(fd: int, data: bytes) -> None:
    view = memoryview(data)
    written = 0
    while written < len(data):
        wrote = os.write(fd, view[written:])
        if wrote <= 0:
            raise OSError("short write")
        written += wrote


def _is_git_ignored(root: Path, rel_path: str) -> bool:
    rc, _ = git_text(root, ["check-ignore", "-q", "--", rel_path])
    return rc == 0


def _stage_temp_file(dreams_fd: int, payload: bytes, check_ignore_root: Path | None = None) -> str:
    for _ in range(16):
        tmp_name = f".dream-tmp-{os.getpid()}-{secrets.token_hex(6)}"
        if check_ignore_root is not None and not _is_git_ignored(
            check_ignore_root, f".dreams/{tmp_name}"
        ):
            raise CliError("refused to stage plan in unignored .dreams directory")
        try:
            fd = os.open(
                tmp_name,
                os.O_WRONLY | os.O_CREAT | os.O_EXCL | NOFOLLOW,
                0o644,
                dir_fd=dreams_fd,
            )
        except FileExistsError:
            continue
        closed = False
        try:
            _write_all(fd, payload)
            os.fsync(fd)
            closed = True
            os.close(fd)
            return tmp_name
        except Exception:
            if not closed:
                try:
                    os.close(fd)
                except OSError:
                    pass
            try:
                os.unlink(tmp_name, dir_fd=dreams_fd)
            except OSError:
                pass
            raise
    raise CliError("failed to allocate temporary dream file")


def _ensure_dreams_gitignore(dreams_fd: int) -> bool:
    tmp_gi = _stage_temp_file(dreams_fd, b"*\n")
    try:
        try:
            os.link(tmp_gi, ".gitignore", src_dir_fd=dreams_fd, dst_dir_fd=dreams_fd)
            return True
        except FileExistsError:
            st_gi = os.lstat(".gitignore", dir_fd=dreams_fd)
            if not stat.S_ISREG(st_gi.st_mode):
                raise CliError("unsafe symlink or non-regular .dreams/.gitignore")
            return False
    finally:
        try:
            os.unlink(tmp_gi, dir_fd=dreams_fd)
        except OSError:
            pass


def write_dream_atomic(root: Path, night_date: str, content: str, is_git_repo: bool) -> dict:
    """Safely create .dreams/.gitignore if needed and atomically write next dream plan."""
    try:
        date.fromisoformat(night_date)
    except ValueError as exc:
        raise CliError(f"invalid night_date: {night_date}") from exc
    if not content or not content.strip():
        raise CliError("empty dream content on stdin")

    root_fd = dreams_fd = -1
    try:
        try:
            root_fd = os.open(root, DIR_FLAGS)
            if not stat.S_ISDIR(os.fstat(root_fd).st_mode):
                raise CliError("target repository root is not a directory")
            try:
                os.mkdir(".dreams", 0o755, dir_fd=root_fd)
            except FileExistsError:
                pass
            dreams_fd = os.open(".dreams", DIR_FLAGS, dir_fd=root_fd)
            if not stat.S_ISDIR(os.fstat(dreams_fd).st_mode):
                raise CliError("refused non-directory .dreams path")

            has_gitignore, created_gitignore = False, False
            try:
                st_gi = os.lstat(".gitignore", dir_fd=dreams_fd)
                if not stat.S_ISREG(st_gi.st_mode):
                    raise CliError("unsafe symlink or non-regular .dreams/.gitignore")
                has_gitignore = True
            except FileNotFoundError:
                pass

            max_today_suffix = 0
            for name in sorted(os.listdir(dreams_fd)):
                try:
                    st_ent = os.lstat(name, dir_fd=dreams_fd)
                except FileNotFoundError:
                    continue
                match = DREAM_FILE_RE.match(name)
                if not stat.S_ISREG(st_ent.st_mode):
                    if match or name.endswith(".md"):
                        raise CliError(
                            f"unsafe symlink or non-regular .dreams/{sanitize_line(name, 60)}"
                        )
                    continue
                if match and match.group(1) == night_date:
                    try:
                        date.fromisoformat(match.group(1))
                    except ValueError:
                        continue
                    max_today_suffix = max(
                        max_today_suffix, int(match.group(2)) if match.group(2) else 1
                    )

            if is_git_repo:
                init_cand = (
                    f"{night_date}.md" if max_today_suffix == 0 else f"{night_date}-{max_today_suffix + 1}.md"
                )
                tmp_probe = f".dream-tmp-{os.getpid()}-probe"
                if not (
                    _is_git_ignored(root, f".dreams/{tmp_probe}")
                    and _is_git_ignored(root, f".dreams/{init_cand}")
                ):
                    if not has_gitignore:
                        if _ensure_dreams_gitignore(dreams_fd):
                            created_gitignore = True
                        has_gitignore = True
                    if not (
                        _is_git_ignored(root, f".dreams/{tmp_probe}")
                        and _is_git_ignored(root, f".dreams/{init_cand}")
                    ):
                        raise CliError("refused to stage plan in unignored .dreams directory")

            payload = (content if content.endswith("\n") else content + "\n").encode("utf-8")
            tmp_name = _stage_temp_file(
                dreams_fd,
                payload,
                check_ignore_root=root if is_git_repo else None,
            )
            try:
                suffix = 1 if max_today_suffix == 0 else max_today_suffix + 1
                for _ in range(100):
                    candidate = f"{night_date}.md" if suffix == 1 else f"{night_date}-{suffix}.md"
                    if is_git_repo and not _is_git_ignored(root, f".dreams/{candidate}"):
                        if not has_gitignore:
                            if _ensure_dreams_gitignore(dreams_fd):
                                created_gitignore = True
                            has_gitignore = True
                        if not _is_git_ignored(root, f".dreams/{candidate}"):
                            raise CliError(f"refused to publish unignored .dreams/{candidate}")
                    try:
                        os.link(tmp_name, candidate, src_dir_fd=dreams_fd, dst_dir_fd=dreams_fd)
                    except FileExistsError:
                        try:
                            st_exist = os.lstat(candidate, dir_fd=dreams_fd)
                        except FileNotFoundError:
                            continue
                        if not stat.S_ISREG(st_exist.st_mode):
                            raise CliError(
                                f"unsafe symlink or non-regular .dreams/{sanitize_line(candidate, 60)}"
                            )
                        suffix += 1
                        continue
                    return {
                        "path": f".dreams/{candidate}",
                        "filename": candidate,
                        "created_gitignore": created_gitignore,
                    }
                raise CliError(f"exhausted dream filename suffixes for {night_date}")
            finally:
                try:
                    os.unlink(tmp_name, dir_fd=dreams_fd)
                except OSError:
                    pass
        except OSError as exc:
            raise CliError(f"unsafe or inaccessible .dreams directory: {exc}") from exc
    finally:
        if dreams_fd >= 0:
            os.close(dreams_fd)
        if root_fd >= 0:
            os.close(root_fd)
