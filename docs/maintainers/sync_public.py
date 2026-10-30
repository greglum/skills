#!/usr/bin/env python3
"""Preview or apply one committed source snapshot to a clean public checkout.

Never commits, pushes, imports history, or changes the source checkout.
"""

import argparse
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import tarfile
import tempfile

PUBLIC_REMOTES = {
    "https://github.com/greglum/agent-toolkit.git",
    "https://github.com/greglum/agent-toolkit",
}
SOURCE = Path(__file__).resolve().parents[2]
# Public-only files the private source does not carry. Public repositories run hosted
# Actions without a budget, so the public Check workflow stays when a snapshot lands.
PUBLIC_ONLY = {".github/workflows/check.yml"}


def git(root, *args):
    return subprocess.check_output(["git", "-C", str(root), *args])


def snapshot(source, revision):
    # A bare clone shares immutable objects, not checkout-local export attributes.
    env = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
    env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull, GIT_ATTR_NOSYSTEM="1")
    with tempfile.TemporaryDirectory(prefix="skills-export-") as directory:
        bare = Path(directory) / "source.git"
        subprocess.run(["git", "clone", "--quiet", "--bare", "--shared", "--template=",
                        str(source), str(bare)], env=env, check=True)
        archive = subprocess.check_output(
            ["git", "--git-dir=" + str(bare), "-c", "core.attributesFile=" + os.devnull,
             "archive", "--format=tar", revision], env=env)
    files = {}
    with tarfile.open(fileobj=io.BytesIO(archive)) as bundle:
        for member in bundle:
            path = PurePosixPath(member.name)
            if path.is_absolute() or ".." in path.parts or ".git" in path.parts:
                raise ValueError(f"Unsafe archive path: {member.name}")
            if member.isdir():
                continue
            if not member.isfile():
                raise ValueError(f"Only regular files are supported: {member.name}")
            if member.name in PUBLIC_ONLY:
                raise ValueError(f"Snapshot must not carry public-only file {member.name}")
            if path.parts[:2] in (("docs", "research"), ("docs", "maintainers")):
                raise ValueError("Snapshot contains internal files; repair committed export rules")
            files[member.name] = (bundle.extractfile(member).read(), 0o755 if member.mode & 0o111 else 0o644)
    if not {"README.md", "LICENSE", "scripts/verify.sh"} <= files.keys():
        raise ValueError("Snapshot lacks required toolkit files")
    return files


def sync(source, revision, target, apply=False):
    source, target = source.resolve(), target.resolve(strict=True)
    if target == source or Path(git(target, "rev-parse", "--show-toplevel").decode().strip()).resolve() != target:
        raise ValueError("Target must be a separate Git checkout root")
    remote = git(target, "remote", "get-url", "origin").decode().strip()
    if remote.startswith("git@"):
        remote = "https://" + remote[4:].replace(":", "/", 1)
    if remote not in PUBLIC_REMOTES:
        raise ValueError("Target origin must be greglum/agent-toolkit")
    if git(target, "status", "--porcelain", "--untracked-files=all"):
        raise ValueError("Target must be clean, including untracked files")
    revision = git(source, "rev-parse", "--verify", revision + "^{commit}").decode().strip()
    files = snapshot(source, revision)
    tracked = {p.decode() for p in git(target, "ls-files", "-z").split(b"\0") if p}
    changed = []
    for name, (data, mode) in files.items():
        path = target / name
        # Check ignored files and ancestor symlinks before any writes or deletions.
        for part in (path, *path.parents):
            if part == target:
                break
            if part.is_symlink():
                raise ValueError(f"Target path traverses a symlink: {name}")
            if part != path and part.exists() and not part.is_dir():
                raise ValueError(f"Target parent is not a directory: {name}")
        if path.exists() and (name not in tracked or not path.is_file()):
            raise ValueError(f"Snapshot would overwrite an unmanaged path: {name}")
        if not path.exists() or path.read_bytes() != data or bool(path.stat().st_mode & 0o111) != bool(mode & 0o111):
            changed.append(name)
    removed = sorted(tracked - files.keys() - PUBLIC_ONLY)
    for name in removed:
        path = target / name
        if path.is_symlink() or not path.is_file():
            raise ValueError(f"Unsupported tracked removal: {name}")
    if apply:
        for name in removed:
            (target / name).unlink()
        for name in changed:
            path = target / name
            path.parent.mkdir(parents=True, exist_ok=True)
            data, mode = files[name]
            path.write_bytes(data)
            path.chmod(mode)
    return {"source_revision": revision, "target": str(target), "applied": apply,
            "changed": sorted(changed), "removed": removed, "file_count": len(files)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("revision", help="Reviewed committed private revision")
    parser.add_argument("target", type=Path, help="Clean public toolkit checkout")
    parser.add_argument("--apply", action="store_true", help="Apply the previewed snapshot locally")
    args = parser.parse_args()
    try:
        print(json.dumps(sync(SOURCE, args.revision, args.target, args.apply), indent=2))
    except (OSError, ValueError, subprocess.SubprocessError, tarfile.TarError) as error:
        parser.exit(1, f"sync-public: {error}\n")


if __name__ == "__main__":
    main()
