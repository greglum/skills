#!/usr/bin/env python3
"""Run the catalog delivery gate and publish its exact-head result to GitHub."""

import datetime
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import tempfile
import time

REPO = "greglum/skills"
CONTEXT = "local-ci"


def output(*args: str) -> str:
    return subprocess.check_output(args, text=True).strip()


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


def run_gate(command: list[str], log: object) -> None:
    child = subprocess.Popen(command, stdout=log, stderr=subprocess.STDOUT,
                             start_new_session=True)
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


def main() -> int:
    root = Path(__file__).resolve().parent.parent
    os.chdir(root)
    os.umask(0o077)
    for signum in (signal.SIGINT, signal.SIGTERM, signal.SIGHUP):
        signal.signal(signum, interrupted)
    sha = output("git", "rev-parse", "HEAD")
    base = output("git", "rev-parse", "origin/main")
    if output("git", "status", "--porcelain"):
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
        with (logs / "checks.log").open("w") as log:
            for command in (["python3", "--version"], ["node", "--version"],
                            ["gitleaks", "dir", ".", "--redact", "--no-banner"],
                            ["gitleaks", "git", ".", "--redact", "--no-banner",
                             f"--log-opts={base}..{sha}"],
                            ["sh", "scripts/verify.sh"]):
                log.write(f"Command: {json.dumps(command)}\n")
                log.flush()
                run_gate(command, log)
        if output("git", "rev-parse", "HEAD") != sha or output("git", "status", "--porcelain"):
            raise RuntimeError("HEAD or source tree changed during local CI")
        if output("git", "rev-parse", "origin/main") != base:
            raise RuntimeError("Reviewed base reference changed during local CI")
        state, description = "success", "Catalog, bundled tests and secret scans passed locally"
    except subprocess.CalledProcessError as error:
        if pending:
            state, description = "failure", "Local check failed; inspect retained logs"
        print(str(error), file=sys.stderr)
    except (OSError, RuntimeError) as error:
        print(str(error), file=sys.stderr)
    finally:
        if pending:
            try:
                post(sha, state, description)
            except (OSError, subprocess.CalledProcessError) as error:
                print(f"Status publication failed: {error}", file=sys.stderr)
                state = "error"
                description = "Status publication failed; delivery is blocked"
        receipt.update(state=state, description=description)
        (logs / "result.json").write_text(json.dumps(receipt, indent=2) + "\n")
    print(f"local-ci {state} for {sha}; logs: {logs}")
    return 0 if state == "success" else 1


if __name__ == "__main__":
    sys.exit(main())
