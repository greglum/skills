#!/usr/bin/env python3
"""Run the catalog delivery gate and publish its exact-head result to GitHub."""

import contextlib
import datetime
import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import time

REPO = "greglum/skills"
CONTEXT = "local-ci"
POLICY_FILES = ((".gitleaks.toml", "--config"), (".gitleaksignore", "--gitleaks-ignore-path"))
GIT_KEEP_ENV = ("GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM")


class PolicyError(RuntimeError):
    """Raised when the candidate checkout would change the trusted Gitleaks policy."""


def _git_env() -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_") or k in GIT_KEEP_ENV}
    env["GIT_NO_REPLACE_OBJECTS"] = "1"
    return env


def output(*args: str) -> str:
    return subprocess.check_output(args, text=True, env=_git_env()).strip()


def output_bytes(*args: str) -> bytes:
    return subprocess.check_output(args, env=_git_env())


def clean_tree(root: Path | None = None) -> bool:
    """Return True only when status is empty and no index entry uses assume-unchanged or skip-worktree."""
    repo = Path.cwd() if root is None else root
    filters = _filter_disable_args(repo)
    repo_arg = ("-C", str(root)) if root is not None else ()
    if output("git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
              "-c", f"core.attributesFile={os.devnull}", *filters, *repo_arg,
              "status", "--ignore-submodules=dirty", "--porcelain", "--untracked-files=all"):
        return False
    return all(
        not entry or entry.startswith(b"H ")
        for entry in output_bytes("git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
                                  *repo_arg, "ls-files", "-v", "-z").split(b"\0")
    )


def post(sha: str, state: str, description: str) -> None:
    command = ["gh", "api", "--method", "POST", f"repos/{REPO}/statuses/{sha}",
               "-f", f"state={state}", "-f", f"context={CONTEXT}",
               "-f", f"description={description}"]
    transient = ("tls handshake timeout", "connection reset", "connection refused",
                 "unexpected eof", "i/o timeout", "context deadline exceeded")
    for attempt in range(3):
        result = subprocess.run(command, capture_output=True, text=True)
        if result.returncode == 0:
            return
        if attempt == 2 or not any(message in result.stderr.lower() for message in transient):
            raise subprocess.CalledProcessError(result.returncode, command, stderr=result.stderr)
        print(f"Transient GitHub connection failure; retrying {state} status.", file=sys.stderr)
        time.sleep(2 ** (attempt + 1))


def interrupted(signum: int, _frame: object) -> None:
    raise InterruptedError(f"Interrupted by signal {signum}")


def run_gate(command: list[str], log: object, cwd: Path | None = None) -> None:
    child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                             cwd=cwd, start_new_session=True, env=_git_env())
    try:
        if child.wait() != 0:
            raise subprocess.CalledProcessError(child.returncode, command)
    finally:
        if child.poll() is None:
            os.killpg(child.pid, signal.SIGTERM)
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                os.killpg(child.pid, signal.SIGKILL)
                child.wait()


def _cleanup_worktree_admin(root: Path, checkout: Path) -> None:
    """Remove only the git worktree admin directory whose gitdir points to checkout/.git."""
    proc = subprocess.run(
        ["git", "-C", str(root), "rev-parse", "--path-format=absolute", "--git-common-dir"],
        capture_output=True, text=True, env=_git_env(),
    )
    if proc.returncode != 0 or not proc.stdout.strip():
        return
    worktrees_dir = Path(proc.stdout.strip()) / "worktrees"
    if not worktrees_dir.is_dir():
        return
    raw_target = checkout / ".git"
    resolved_target = raw_target.resolve(strict=False)
    for entry in worktrees_dir.iterdir():
        if entry.is_symlink() or not entry.is_dir():
            continue
        gitdir_file = entry / "gitdir"
        if not gitdir_file.is_file():
            continue
        raw_text = gitdir_file.read_text(encoding="utf-8", errors="replace").strip()
        if not raw_text:
            continue
        raw_path = Path(raw_text)
        matched = raw_path == raw_target
        if not matched:
            try:
                candidate = (raw_path if raw_path.is_absolute() else entry / raw_path).resolve(strict=False)
                matched = candidate == resolved_target
            except (OSError, RuntimeError):
                matched = False
        if matched:
            shutil.rmtree(entry, ignore_errors=True)


def _filter_disable_args(root: Path) -> list[str]:
    proc = subprocess.run(
        ["git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
         "-C", str(root), "config", "--includes", "--null", "--list"],
        capture_output=True, env=_git_env(),
    )
    if proc.returncode != 0:
        raise RuntimeError(f"Failed to inspect git filter config in {root}")
    args, seen = [], set()
    for rec in proc.stdout.split(b"\x00"):
        key = rec.split(b"\n", 1)[0].decode("utf-8", "surrogateescape")
        if "." not in key:
            continue
        sec, rest = key.split(".", 1)
        if "." not in rest:
            continue
        subsec, var = rest.rsplit(".", 1)
        var_low = var.lower()
        if sec.lower() != "filter" or var_low not in ("clean", "process", "smudge"):
            continue
        if "=" in key or "\n" in key:
            raise RuntimeError(f"Unsupported filter config key: {key}")
        for suffix, val in ((var_low, ""), ("required", "false")):
            if (subsec, suffix) not in seen:
                seen.add((subsec, suffix))
                args.extend(["-c", f"filter.{subsec}.{suffix}={val}"])
    return args


@contextlib.contextmanager
def clean_worktree(root: Path, sha: str, logs: Path):
    """Create and verify a clean detached worktree at sha, always removing it on exit."""
    checkout = logs / "checkout"
    filters = _filter_disable_args(root)
    env = _git_env()
    try:
        subprocess.run(
            ["git", "--no-replace-objects", "--no-optional-locks", "-c", f"core.hooksPath={os.devnull}",
             "-c", "core.fsmonitor=false", "-c", "core.symlinks=true", "-c", f"core.attributesFile={os.devnull}", *filters,
             "-C", str(root), "worktree", "add", "--detach", "--no-checkout", str(checkout), sha],
            check=True, capture_output=True, env=env,
        )
        checkout_filters = _filter_disable_args(checkout)
        subprocess.run(
            ["git", "--no-replace-objects", "--no-optional-locks", "-c", f"core.hooksPath={os.devnull}",
             "-c", "core.fsmonitor=false", "-c", "core.symlinks=true", "-c", f"core.attributesFile={os.devnull}", *checkout_filters,
             "-C", str(checkout), "checkout", "--force", "--detach", sha],
            check=True, capture_output=True, env=env,
        )
        if output("git", "--no-replace-objects", "--no-optional-locks", "-C", str(checkout), "rev-parse", "HEAD") != sha:
            raise RuntimeError("Clean worktree HEAD mismatch")
        if output("git", "--no-replace-objects", "--no-optional-locks", "-c", "core.fsmonitor=false",
                  "-c", "core.symlinks=true", "-c", f"core.attributesFile={os.devnull}", *checkout_filters,
                  "-C", str(checkout), "status", "--ignore-submodules=dirty", "--porcelain", "--untracked-files=all"):
            raise RuntimeError("Clean worktree is not clean")
        for dirpath, dirnames, filenames in os.walk(checkout, followlinks=False):
            for name in (*dirnames, *filenames):
                lower = name.lower()
                if lower == "__pycache__" or lower.endswith((".pyc", ".pyo")):
                    raise RuntimeError(f"Unexpected Python bytecode in clean worktree: {Path(dirpath) / name}")
        expected_verify = trusted_blob(root, sha, "scripts/verify.sh")
        for rec in output_bytes("git", "--no-replace-objects", "--no-optional-locks", "-C", str(root),
                                "ls-tree", "-r", "-z", sha).split(b"\0"):
            if not rec:
                continue
            meta, path_b = rec.split(b"\t", 1)
            if meta.split(b" ", 1)[0] == b"120000":
                raise RuntimeError(f"Committed symlink not allowed in commit {sha}: {path_b.decode('utf-8', 'surrogateescape')}")
        root_fd = dir_fd = file_fd = -1
        try:
            root_fd = os.open(checkout, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            dir_fd = os.open("scripts", os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=root_fd)
            file_fd = os.open("verify.sh", os.O_RDONLY | os.O_NOFOLLOW | getattr(os, "O_NONBLOCK", 0),
                              dir_fd=dir_fd)
            if not stat.S_ISREG(os.fstat(file_fd).st_mode):
                raise RuntimeError(f"Expected regular file: {checkout / 'scripts/verify.sh'}")
            chunks = []
            while chunk := os.read(file_fd, 65536):
                chunks.append(chunk)
            if b"".join(chunks) != expected_verify:
                raise RuntimeError(f"Clean worktree verify.sh differs from commit {sha}")
        except OSError as error:
            raise RuntimeError(f"Invalid clean worktree verification script: {error}") from error
        finally:
            for fd in (file_fd, dir_fd, root_fd):
                if fd >= 0:
                    os.close(fd)
        yield checkout
    finally:
        subprocess.run(["git", "-C", str(root), "worktree", "remove", "--force", str(checkout)],
                       capture_output=True, env=_git_env())
        if checkout.is_symlink():
            checkout.unlink(missing_ok=True)
        elif checkout.exists():
            shutil.rmtree(checkout, ignore_errors=True)
        _cleanup_worktree_admin(root, checkout)


def unavailable(error: subprocess.CalledProcessError) -> bool:
    """Return True when Gitleaks could not scan, as distinct from exit 2 for a found secret."""
    return error.cmd[0] == "gitleaks" and error.returncode != 2


def trusted_blob(root: Path, base: str, name: str) -> bytes | None:
    """Return a policy file's bytes at the trusted base, or None when the base lacks it."""
    entry = output("git", "--no-replace-objects", "-C", str(root), "ls-tree", base, "--", name)
    if not entry:
        return None
    lines = entry.splitlines()
    mode = lines[0].split(" ", 1)[0]
    if len(lines) != 1 or mode not in ("100644", "100755"):
        raise RuntimeError(f"Expected regular file in commit {base}: {name} (mode {mode})")
    return subprocess.check_output(
        ["git", "--no-replace-objects", "-C", str(root), "cat-file", "blob", f"{base}:{name}"],
        env=_git_env(),
    )


def gitleaks_policy(root: Path, base: str, directory: Path) -> tuple[list[str], dict]:
    """Pin Gitleaks policy to the trusted base (origin/main) so the candidate cannot weaken scans.

    Gitleaks also reads .gitleaks.toml and .gitleaksignore from the scanned tree, so a
    policy file on disk must match the base blob byte for byte, or the run fails closed.
    The scans then use private copies of the base policy and ignore gitleaks:allow.
    """
    for name in ("GITLEAKS_CONFIG", "GITLEAKS_CONFIG_TOML"):
        os.environ.pop(name, None)
    flags, record = ["--ignore-gitleaks-allow"], {}
    for name, flag in POLICY_FILES:
        trusted = trusted_blob(root, base, name)
        local = root / name
        present = local.is_symlink() or local.exists()
        if present != (trusted is not None) or (
                present and (local.is_symlink() or local.read_bytes() != trusted)):
            raise PolicyError(f"Candidate {name} differs from trusted base {base}")
        if trusted is None and flag == "--config":
            record[name] = {"mode": "builtin", "sha256": None}
            continue
        data = trusted or b""
        copy = directory / f"trusted{name}"
        copy.write_bytes(data)
        flags += [flag, str(copy)]
        record[name] = {"mode": "empty" if trusted is None else "base",
                        "sha256": hashlib.sha256(data).hexdigest()}
    return flags, record


def write_receipt(path: Path, receipt: dict, state: str, description: str) -> bool:
    """Persist the receipt, returning False instead of raising when the write fails."""
    receipt.update(state=state, description=description)
    try:
        path.write_text(json.dumps(receipt, indent=2) + "\n")
        return True
    except OSError as error:
        print(f"Receipt write failed: {error}", file=sys.stderr)
        return False


def publish(sha: str, state: str, description: str, receipt: dict, path: Path,
            pending: bool) -> tuple[str, str]:
    """Persist the local receipt, then publish its status, so success never lacks a receipt.

    A failed receipt write demotes the run to error before anything is posted. A failed
    post rewrites the receipt as error, so the receipt never claims an unaccepted status.
    """
    if not write_receipt(path, receipt, state, description):
        state, description = "error", "Local receipt write failed; delivery is blocked"
    if pending:
        try:
            post(sha, state, description)
        except (OSError, subprocess.CalledProcessError) as error:
            print(f"Status publication failed: {error}", file=sys.stderr)
            state, description = "error", "Status publication failed; delivery is blocked"
            write_receipt(path, receipt, state, description)
    return state, description


def main() -> int:
    os.environ["GIT_NO_REPLACE_OBJECTS"] = "1"
    root = Path(__file__).resolve().parent.parent
    os.chdir(root)
    os.umask(0o077)
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupted)
    sha = output("git", "rev-parse", "HEAD")
    base = output("git", "rev-parse", "origin/main")
    if not clean_tree(root):
        print("Local CI requires a clean checkout.", file=sys.stderr)
        return 1
    state_root = Path(os.environ.get("XDG_STATE_HOME", str(Path.home() / ".local/state")))
    directory = state_root / "skills-ci"
    directory.mkdir(parents=True, exist_ok=True)
    logs = Path(tempfile.mkdtemp(prefix=f"{sha[:12]}-", dir=directory))
    receipt = {"head": sha, "base": base,
               "started": datetime.datetime.now(datetime.timezone.utc).isoformat()}
    print(f"Logs: {logs}", flush=True)
    pending = False
    state = "error"
    description = "Local validation interrupted or unavailable; inspect retained logs"
    try:
        post(sha, "pending", "Catalog delivery checks running locally")
        pending = True
        policy, receipt["gitleaks_policy"] = gitleaks_policy(root, base, logs)
        with (logs / "checks.log").open("w") as log, clean_worktree(root, sha, logs) as checkout:
            for command, cwd in (
                (["python3", "--version"], None),
                (["node", "--version"], None),
                (["gitleaks", "dir", ".", "--redact", "--no-banner",
                  "--exit-code", "2", *policy], checkout),
                (["gitleaks", "git", ".", "--redact", "--no-banner",
                  "--exit-code", "2", f"--log-opts=--diff-merges=separate --text --no-textconv {base}..{sha}", *policy], root),
                (["sh", "scripts/verify.sh"], checkout),
            ):
                log.write(f"Command: {json.dumps(command)}\n")
                log.flush()
                run_gate(command, log, cwd=cwd)
        if output("git", "rev-parse", "HEAD") != sha or not clean_tree(root):
            raise RuntimeError("HEAD or source tree changed during local CI")
        if output("git", "rev-parse", "origin/main") != base:
            raise RuntimeError("Reviewed base reference changed during local CI")
        state = "success"
        description = f"Catalog, bundled tests and secret scans passed locally (base {base})"
    except subprocess.CalledProcessError as error:
        if pending and not unavailable(error):
            state, description = "failure", "Local check failed; inspect retained logs"
        print(str(error), file=sys.stderr)
    except PolicyError as error:
        state, description = "failure", "Candidate changes Gitleaks policy; delivery is blocked"
        receipt["gitleaks_policy"] = {"rejected": str(error)}
        print(str(error), file=sys.stderr)
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
    finally:
        state, description = publish(sha, state, description, receipt, logs / "result.json", pending)
    print(f"local-ci {state} for {sha}; logs: {logs}")
    return 0 if state == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
