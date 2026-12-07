#!/usr/bin/env python3
"""Link this catalog's skills into the harness skill directories.

~/.agents/skills/<name>        -> <repo>/skills/<name>             (Codex and other agents read here)
~/.claude/skills/<name>        -> ../../.agents/skills/<name>      (Claude Code reads here), except the
                                                                    skills harnesses.json keeps Codex-only
~/.gemini/config/skills/<name> -> ../../../.agents/skills/<name>   (Antigravity, with --harness all;
                                                                    --harness antigravity links directly),
                                                                    except the same Codex-only skills

An installed real directory whose files match the catalog copy is archived under
~/.agents/skills-archive/pre-catalog-<stamp>/ and replaced by the link. One that differs is
left alone and reported: copy its edits into the catalog first.

A link into this clone's skills/ for a skill no longer in the catalog, or a Claude or Antigravity
link for a Codex-only skill, is reported as stale. Nothing is deleted unless --prune-stale or --prune-only
is given, which remove only those links; --prune-only also installs nothing.

--pack names groups from packs.json and combines with --only; --list-packs shows them. When a
selected skill has companions (packs.json) missing from a selected harness, the run warns
and names them. It never installs a companion on its own.
"""

import argparse
import errno
import os
import shutil
import stat
import sys
import time
from pathlib import Path
from typing import Callable

if __name__ == "__main__":
    _script_dir = str(Path(__file__).resolve().parent)
    if _script_dir not in sys.path:
        sys.path.insert(0, _script_dir)

import install_links
from install_links import DIR_FD_SUPPORTED, PRUNE_UNAVAILABLE_ERROR, StaleLink, resolve_path
from manifests import load_manifest, validate_harnesses_data, validate_packs_data

REPO = Path(__file__).resolve().parent.parent
SKILLS = REPO / "skills"
PACKS = REPO / "packs.json"
AGENTS = ".agents/skills"
CLAUDE = ".claude/skills"
ANTIGRAVITY = ".gemini/config/skills"
HARNESS_ROOTS = {
    "both": (AGENTS, CLAUDE),
    "codex": (AGENTS,),
    "claude": (CLAUDE,),
    "antigravity": (ANTIGRAVITY,),
    "all": (AGENTS, CLAUDE, ANTIGRAVITY),
}


def _dir_fd_supported() -> bool:
    return DIR_FD_SUPPORTED and install_links.DIR_FD_SUPPORTED


def read_manifest(path: Path, validate, names: set[str] | None) -> dict:
    return load_manifest(path, validate, names)


def load_packs(names: set[str] | None = None) -> dict:
    """Return pack data or an empty dict when packs.json is absent."""
    return read_manifest(PACKS, validate_packs_data, names) if os.path.lexists(PACKS) else {}


def regular_file(path: Path) -> bool:
    try:
        return stat.S_ISREG(path.lstat().st_mode)
    except OSError:
        return False


def validate_skill(source: Path) -> None:
    if not stat.S_ISDIR(source.lstat().st_mode) or not regular_file(source / "SKILL.md"):
        raise ValueError(f"{source} must be a real directory with a regular SKILL.md")
    pending = [source]
    while pending:
        for entry in pending.pop().iterdir():
            mode = entry.lstat().st_mode
            if stat.S_ISDIR(mode):
                pending.append(entry)
            elif not stat.S_ISREG(mode):
                raise ValueError(f"{entry} is a symlink or special file")


def split_names(value: str) -> list[str] | None:
    """Comma-separated names, trimmed; None when any is empty."""
    names = [name.strip() for name in value.split(",")]
    return names if all(names) else None


def list_packs(packs: dict) -> int:
    if not packs.get("packs"):
        print("No packs: packs.json is missing or empty.", file=sys.stderr)
        return 2
    for name, skills in packs["packs"].items():
        print(f"{name:<20} {len(skills):>3} skills  {', '.join(skills)}")
    return 0


def missing_companions(
    outcomes: dict[str, dict[str, str]], packs: dict, home: Path, codex_only: set[str], dry: bool,
) -> dict:
    """Check each harness where the selected skill and its companion can be installed."""
    missing = {}
    for name, results in outcomes.items():
        for companion in packs.get("companions", {}).get(name, []):
            for root in results:
                if root != AGENTS and (name in codex_only or companion in codex_only):
                    continue
                outcome = outcomes.get(companion, {}).get(root)
                if outcome is not None:
                    if outcome.startswith("conflict") or outcome == "skipped":
                        missing.setdefault(name, []).append(companion)
                        break
                    if dry:
                        continue
                if not regular_file(home / root / companion / "SKILL.md"):
                    missing.setdefault(name, []).append(companion)
                    break
    return missing


def _read_reg_entry(path: Path) -> tuple[bool, bytes] | None:
    try:
        fd = os.open(path, install_links._FILE_FLAGS)
    except OSError:
        return None
    try:
        st = os.fstat(fd)
        if not stat.S_ISREG(st.st_mode):
            return None
        chunks: list[bytes] = []
        while chunk := os.read(fd, 65536):
            chunks.append(chunk)
        return bool(st.st_mode & 0o111), b"".join(chunks)
    except OSError:
        return None
    finally:
        os.close(fd)


def same_tree(a: Path, b: Path) -> bool:
    left, right = a.lstat().st_mode, b.lstat().st_mode
    if stat.S_IFMT(left) != stat.S_IFMT(right):
        return False
    if stat.S_ISLNK(left):
        return a.readlink() == b.readlink()
    if stat.S_ISREG(left):
        ea, eb = _read_reg_entry(a), _read_reg_entry(b)
        return ea is not None and ea == eb
    if not stat.S_ISDIR(left):
        return False
    ignored = {".DS_Store", "__pycache__"}
    entries = {p.name for p in a.iterdir()} - ignored
    return entries == {p.name for p in b.iterdir()} - ignored and all(
        same_tree(a / name, b / name) for name in entries
    )


def same_link(dest: Path, source: Path) -> bool:
    try:
        return dest.resolve() == source.resolve()
    except (OSError, RuntimeError):
        return False


_restore_archived_dir = install_links.restore_archived_dir


def link_agents(name: str, home: Path, archive: Path, dry: bool) -> str:
    source = SKILLS / name
    dest = home / AGENTS / name
    if dry:
        if dest.is_symlink():
            if same_link(dest, source):
                return "ok"
            return f"conflict: {dest} links to {dest.readlink()}"
        if dest.exists():
            if not dest.is_dir() or not same_tree(dest, source):
                return f"conflict: {dest} differs from the catalog; copy its edits into {source} first"
            return f"linked (archived the identical copy to {archive / name})"
        return "linked"
    return install_links.link_agents_locked(
        name, source, dest, archive, dir_fd_supported=_dir_fd_supported(), same_tree_fn=same_tree
    )


def link_mirror(name: str, home: Path, root: str, dry: bool, *, shared: bool = True) -> str:
    dest = home / root / name
    parent = resolve_path(dest.parent)
    source = resolve_path(home / AGENTS) / name if shared else SKILLS / name
    if dry:
        if dest.is_symlink():
            if same_link(dest, source) or (shared and same_link(dest, SKILLS / name)):
                return "ok"
            return f"conflict: {dest} links to {dest.readlink()}"
        if dest.exists():
            return f"conflict: {dest} is a real file or directory"
        return "linked"
    dest.parent.mkdir(parents=True, exist_ok=True)
    pinned_parent = resolve_path(dest.parent)
    pinned_dest = pinned_parent / name
    target = Path(os.path.relpath(source, pinned_parent)) if shared else source
    parent_fd = install_links.open_pinned_dir(pinned_parent)
    fd_arg = parent_fd if (_dir_fd_supported() and install_links.DIR_FD_OPS_SUPPORTED) else None
    try:
        if install_links.fcntl is not None:
            install_links.fcntl.flock(parent_fd, install_links.fcntl.LOCK_EX)
        st = install_links._lstat_entry(fd_arg, pinned_dest, name)
        if st is not None:
            if stat.S_ISLNK(st.st_mode):
                raw = install_links._readlink_entry(fd_arg, pinned_dest, name)
                if install_links.same_link_raw(pinned_parent, raw, source):
                    return "ok"
                return f"conflict: {dest} links to {raw}"
            return f"conflict: {dest} is a real file or directory"
        if not os.path.samestat(os.fstat(parent_fd), os.stat(pinned_parent)):
            raise OSError(errno.ENOTDIR, "destination directory changed under lock", str(dest.parent))
        install_links._symlink_entry(target, fd_arg, pinned_dest, name)
        return "linked"
    except OSError as error:
        if getattr(error, "filename", None) == name:
            error.filename = str(dest)
        if getattr(error, "filename2", None) == name:
            error.filename2 = str(dest)
        raise
    finally:
        if install_links.fcntl is not None:
            try:
                install_links.fcntl.flock(parent_fd, install_links.fcntl.LOCK_UN)
            except OSError:
                pass
        os.close(parent_fd)


def link_claude(name: str, home: Path, dry: bool, *, shared: bool = True) -> str:
    return link_mirror(name, home, ".claude/skills", dry, shared=shared)


def link_antigravity(name: str, home: Path, dry: bool, *, shared: bool = True) -> str:
    return link_mirror(name, home, ".gemini/config/skills", dry, shared=shared)


def stale_links(home: Path, codex_only: set[str]) -> list[StaleLink]:
    return install_links.stale_links(
        home,
        codex_only,
        skills=SKILLS,
        roots=HARNESS_ROOTS["all"],
        agents_root=AGENTS,
        dir_fd_supported=_dir_fd_supported(),
    )


def prune_stale_link(
    entry: StaleLink,
    codex_only: set[str] | None = None,
    *,
    codex_only_loader: Callable[[], set[str]] | None = None,
) -> bool:
    return install_links.prune_stale_link(
        entry,
        dir_fd_supported=_dir_fd_supported(),
        codex_only=codex_only,
        codex_only_loader=codex_only_loader,
        skills=SKILLS,
        agents_root=AGENTS,
    )


def _catalog_names() -> list[str]:
    if SKILLS.is_symlink():
        raise ValueError(f"{SKILLS} must be a real directory")
    return sorted(
        p.name for p in SKILLS.iterdir()
        if not p.is_symlink() and p.is_dir() and any(entry.name == "SKILL.md" for entry in p.iterdir())
    )


def _load_codex_only() -> set[str]:
    catalog = set(_catalog_names())
    return set(read_manifest(REPO / "harnesses.json", validate_harnesses_data, catalog)["codex_only"])


def report_unknown(unknown: list[str], stale: list[StaleLink]) -> int:
    """Refuse the selection and change nothing, but still show the links a pull left stale."""
    for entry in stale:
        print(f"stale: {entry.link} links to {entry.raw_target} ({entry.reason}); kept")
    sys.stdout.flush()
    removed = sorted({entry.name for entry in stale} & set(unknown))
    print(f"unknown skills: {', '.join(unknown)}. docs/catalog.md lists every current name.", file=sys.stderr)
    if removed:
        print(f"{', '.join(removed)} left the catalog: drop it from --only. To remove only the stale "
              "links above and install nothing, run this with --prune-only.", file=sys.stderr)
    return 2


def check_destination_roots(home: Path, roots: tuple[str, ...], names: list[str], codex_only: set[str]) -> None:
    resolve_path(home)
    selected = set(names)
    active = [root for root in roots if root == AGENTS or selected - codex_only]
    for root in active:
        path = home / root
        while path != home:
            if os.path.lexists(path):
                try:
                    is_dir = stat.S_ISDIR(path.stat().st_mode)
                except OSError as error:
                    if error.errno == errno.ELOOP:
                        raise ValueError(f"symlink loop at {path}") from error
                    is_dir = False
                if not is_dir:
                    raise ValueError(f"{path} is not a folder, and a skills folder belongs there. Move it and rerun.")
            path = path.parent
    agents = resolve_path(home / AGENTS) if AGENTS in active or (home / AGENTS).is_dir() else None
    if agents is None:
        return
    writing_codex_only = AGENTS in active and bool(selected & codex_only)
    if not writing_codex_only and not any(os.path.lexists(agents / name) for name in codex_only):
        return
    for root in (CLAUDE, ANTIGRAVITY):
        if AGENTS not in active and root not in active:
            continue
        try:
            mirror = resolve_path(home / root)
        except ValueError:
            continue
        if mirror == agents:
            raise ValueError(f"{home / root} shares {home / AGENTS} and exposes Codex-only skills")


def run(a: argparse.Namespace) -> int:
    home = Path(a.home)
    resolve_path(home)
    names = _catalog_names()
    catalog = set(names)
    codex_only = set(read_manifest(REPO / "harnesses.json", validate_harnesses_data, catalog)["codex_only"])
    packs = {} if (a.prune_only and not a.list_packs) else load_packs(catalog)
    if a.list_packs:
        return list_packs(packs)
    if a.prune_only:
        names = []
    elif a.only is not None or a.pack is not None:
        wanted = []
        if a.only is not None:
            wanted = split_names(a.only)
            if wanted is None:
                print("--only needs comma-separated skill names, with none empty; leave it out for the whole catalog.",
                      file=sys.stderr)
                return 2
        if a.pack is not None:
            chosen, valid = split_names(a.pack), packs.get("packs", {})
            if chosen is None:
                print("--pack needs comma-separated pack names, with none empty.", file=sys.stderr)
                return 2
            bad = sorted(set(chosen) - set(valid))
            if bad:
                print(f"unknown packs: {', '.join(bad)}. Valid packs: {', '.join(valid) or 'none (no packs.json)'}. "
                      "--list-packs shows them.", file=sys.stderr)
                return 2
            wanted += [skill for pack in chosen for skill in valid[pack]]
        unknown = sorted(set(wanted) - set(names))
        if unknown:
            return report_unknown(unknown, stale_links(home, codex_only))
        names = [n for n in names if n in wanted]
    roots = HARNESS_ROOTS[a.harness]
    for name in names:
        validate_skill(SKILLS / name)
    if names:
        check_destination_roots(home, roots, names, codex_only)
    pruning = a.prune_stale or a.prune_only
    prune = pruning and not a.dry_run
    if prune and not _dir_fd_supported():
        raise ValueError(PRUNE_UNAVAILABLE_ERROR)
    archive = home / ".agents/skills-archive" / f"pre-catalog-{time.strftime('%Y%m%dT%H%M%S')}-{time.time_ns()}"
    outcomes = {}
    conflicts = 0
    shared = AGENTS in roots
    for name in names:
        results = {}
        for root in roots:
            if root == AGENTS:
                result = link_agents(name, home, archive, a.dry_run)
            elif results.get(AGENTS, "").startswith("conflict"):
                result = "skipped"
            elif name in codex_only:
                result = "codex only"
            else:
                result = link_mirror(name, home, root, a.dry_run, shared=shared)
            results[root] = result
            conflicts += result.startswith("conflict")
        outcomes[name] = results
        agents, claude, antigravity = (results.get(root, "not selected") for root in HARNESS_ROOTS["all"])
        line = f"{name:<26} agents: {agents}; claude: {claude}"
        if ANTIGRAVITY in roots:
            line += f"; antigravity: {antigravity}"
        print(line)
    stale = stale_links(home, codex_only)
    actions = {}
    if prune:
        for index, entry in sorted(enumerate(stale), key=lambda pair: pair[1].root == AGENTS):
            removed = prune_stale_link(entry, codex_only=codex_only, codex_only_loader=_load_codex_only)
            actions[index] = "removed" if removed else "skipped (changed before removal)"
    for index, entry in enumerate(stale):
        action = actions[index] if prune else ("would remove" if pruning else "kept; --prune-stale removes it")
        print(f"stale: {entry.link} links to {entry.raw_target} ({entry.reason}); {action}")
    print(f"\n{len(names)} skills, {conflicts} conflicts, {len(stale)} stale links"
          f"{' (dry run, nothing changed)' if a.dry_run else ''}")
    missing = missing_companions(outcomes, packs, home, codex_only, a.dry_run)
    for name, needed in missing.items():
        print(f"warning: {name} works with {', '.join(needed)}; missing from a selected harness.")
    if missing:
        extra = sorted({c for needed in missing.values() for c in needed})
        harness = f" --harness {a.harness}" if a.harness != "both" else ""
        print(f"To add them: python3 scripts/install.py{harness} --only {','.join(extra)}")
    return 1 if conflicts else 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--dry-run", action="store_true", help="print the plan and change nothing")
    ap.add_argument("--only", help="comma-separated skill names")
    ap.add_argument("--pack", help="comma-separated pack names from packs.json; combines with --only")
    ap.add_argument("--list-packs", action="store_true", help="print each pack and its skills, then exit")
    ap.add_argument("--harness", choices=["both", "codex", "claude", "antigravity", "all"], default="both",
                    help="install for Codex and Claude Code (both, default), Codex, Claude Code, Antigravity, or all three")
    ap.add_argument("--prune-stale", action="store_true",
                    help="after installing, remove stale links into this catalog; nothing else is removed")
    ap.add_argument("--prune-only", action="store_true",
                    help="remove stale links into this catalog and install nothing")
    ap.add_argument("--home", default=str(Path.home()), help=argparse.SUPPRESS)
    a = ap.parse_args()
    if a.prune_only and (a.only is not None or a.pack is not None or a.prune_stale):
        ap.error("--prune-only takes no --only, --pack or --prune-stale")
    try:
        return run(a)
    except ValueError as error:
        print(f"Stopped: {error}", file=sys.stderr)
        return 2
    except (OSError, shutil.Error) as error:
        path = getattr(error, "filename2", None) or getattr(error, "filename", None)
        detail = f"{getattr(error, 'strerror', None) or error}{f': {path}' if path else ''}"
        print(f"Stopped: {detail}. Fix that path and rerun; any links already made stay in place.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
