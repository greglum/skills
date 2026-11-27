"""Leak-scanning helpers for machine paths, emails, temporary paths, and private names."""

import os
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
LOCAL_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789._%+-")
LABEL_CHARS = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-")
EXAMPLE_DOMAIN_RE = re.compile(r"(?:^|\.)(?:example|example\.(?:com|org|net))$", re.IGNORECASE)
EXAMPLE_GIT_SSH_RE = re.compile(r"git@github\.com[:/]example/", re.IGNORECASE)
TEMP_RE = re.compile(r"/private/tmp\b")
LEAK_ROOTS = ("README.md", "THIRD_PARTY_NOTICES.md", "docs")
TEXT_SUFFIXES = {
    ".md", ".mjs", ".js", ".py", ".sh", ".yaml", ".yml", ".json", ".jsonl", ".sarif",
    ".csv", ".txt", ".toml", ".ini", ".html", ".css", ".svg", ".ts", "",
}
PRIVATE_NAMES = Path.home() / ".config/skills/private-names.txt"
HOME_RE = re.compile(
    r"(?<![A-Za-z0-9._~:/-])(?:/(?:Users|home)/[A-Za-z0-9._-]+/|[A-Za-z]:[\\/]+Users[\\/]+[^\\/\s]+[\\/])"
)


def iter_email_matches(line: str):
    """Yield (start, domain) for email-shaped tokens in O(n) time without regex backtracking."""
    if "@" not in line:
        return
    length = len(line)
    pos = line.find("@")
    while pos != -1:
        start = pos
        while start > 0 and line[start - 1] in LOCAL_CHARS:
            start -= 1
        if start < pos:
            i = pos + 1
            labels = []
            while i < length and line[i] in LABEL_CHARS:
                lstart = i
                while i < length and line[i] in LABEL_CHARS:
                    i += 1
                labels.append((lstart, i))
                if i + 1 < length and line[i] == "." and line[i + 1] in LABEL_CHARS:
                    i += 1
                else:
                    break
            for lstart, lend in reversed(labels[1:]):
                if (
                    lend - lstart >= 2
                    and line[lstart].isascii()
                    and line[lstart].isalpha()
                    and line[lstart + 1].isascii()
                    and line[lstart + 1].isalpha()
                ):
                    tld_end = lstart + 2
                    while tld_end < lend and line[tld_end].isascii() and line[tld_end].isalpha():
                        tld_end += 1
                    yield start, line[pos + 1:tld_end]
                    break
        pos = line.find("@", pos + 1)


def is_allowed_test_email(path: Path, line: str, start: int, domain: str) -> bool:
    """Allow RFC 2606 example domains and synthetic github.com/example/ SSH URLs in Python tests."""
    if not (path.name.startswith("test_") and path.suffix == ".py"):
        return False
    if EXAMPLE_DOMAIN_RE.search(domain):
        return True
    return EXAMPLE_GIT_SSH_RE.match(line, start) is not None


def leak_errors(path: Path, line: str, n: int) -> list[str]:
    """Machine-specific or personal details that must not ship."""
    found = []
    if HOME_RE.search(line):
        found.append(f"{path}:{n}: machine-specific home path; use ~")
    if any(not is_allowed_test_email(path, line, start, domain) for start, domain in iter_email_matches(line)):
        found.append(f"{path}:{n}: email address")
    if TEMP_RE.search(line):
        found.append(f"{path}:{n}: local temporary path")
    return found


def _skip_dir(name: str, include_hidden: bool) -> bool:
    if name in (".git", "__pycache__"):
        return True
    if include_hidden:
        return False
    return name.startswith(".") and name not in (".github", ".githooks")


def _iter_text_files(root: Path, include_hidden: bool = False):
    if root.is_file():
        if root.name not in (".git", "__pycache__") and root.suffix.lower() in TEXT_SUFFIXES:
            yield root
        return
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dir_path = Path(dirpath)
        dirnames[:] = sorted(
            name for name in dirnames
            if not _skip_dir(name, include_hidden) and not (dir_path / name).is_symlink()
        )
        for name in sorted(filenames):
            if name in (".git", "__pycache__"):
                continue
            path = dir_path / name
            if path.is_symlink() or not path.is_file():
                continue
            if path.suffix.lower() in TEXT_SUFFIXES:
                yield path


def text_files(root: Path, include_hidden: bool = False):
    """Text files under root (a file or folder), skipping Git data, caches, and hidden tool folders."""
    if root.is_symlink():
        raise ValueError(f"{root}: scan root must not be a symbolic link")
    return _iter_text_files(root, include_hidden=include_hidden)


def check_private_names(
    names_file: Path | None = None,
    root: Path | None = None,
) -> tuple[list[str], str | None]:
    """Scan every text file for locally listed private names. Returns (errors, skip notice)."""
    resolved_names = PRIVATE_NAMES if names_file is None else names_file
    resolved_root = REPO if root is None else root
    if resolved_root.is_symlink():
        raise ValueError(f"{resolved_root}: scan root must not be a symbolic link")
    if not resolved_names.is_file():
        return [], "private-name check skipped: no ~/.config/skills/private-names.txt"
    names = [s.strip() for s in resolved_names.read_text().splitlines() if s.strip() and not s.lstrip().startswith("#")]
    patterns = [re.compile(rf"(?<![A-Za-z0-9]){re.escape(name)}(?![A-Za-z0-9])", re.I) for name in names]
    errors = []
    for path in text_files(resolved_root):
        for n, line in enumerate(path.read_text(errors="replace").splitlines(), 1):
            errors += [f"{path}:{n}: private name pattern {i}" for i, p in enumerate(patterns, 1) if p.search(line)]
    return errors, None
