"""Read-only GitHub CLI collector and text sanitizer for dream-queue."""

from __future__ import annotations

import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit

GIT_KEEP_ENV = frozenset({"GIT_CONFIG_GLOBAL", "GIT_CONFIG_SYSTEM", "GIT_CONFIG_NOSYSTEM"})
CONTROL_SPACE_RE = re.compile(r"[\x00-\x1f\x7f-\x9f\u2028\u2029]+")
HIDDEN_STRIP_RE = re.compile(
    r"[\u061c\u180e\u200b-\u200f\u202a-\u202e\u2060-\u2069\ufeff\U000e0000-\U000e01ef]"
)
HTTPS_CRED_RE = re.compile(r"(https?://)([^/@\s]+)@", re.IGNORECASE)
ANY_SCHEME_CRED_RE = re.compile(r"(://)([^/@\s]+)@")
USERPASS_CRED_RE = re.compile(r"(://)([^/:@\s]*:[^/@\s]*)@")
QUERY_SECRET_RE = re.compile(
    r"([?&](?:access_token|token|api_key|key|secret|sig|signature|auth|password)=)[^&\s#]+",
    re.IGNORECASE,
)
ASSIGN_SECRET_RE = re.compile(
    r"""(?<![A-Za-z0-9_])((?:["']?(?:[A-Za-z0-9_-]{0,40}[_-])?(?:password|passwd|secret|token|api[_-]?key|access[_-]?key|private[_-]?key|secret[_-]?key)["']?)\s*[:=]\s*)(?!\[REDACTED(?::token)?\](?=$|[\s&#]))(?:"(?:\\.|[^"\\\n])*"|'(?:\\.|[^'\\\n])*'|[^\s&]+)""",
    re.IGNORECASE,
)
TOKEN_RE = re.compile(
    r"\b(?:gh[pousr]_[A-Za-z0-9_]{10,}|github_pat_[A-Za-z0-9_]{10,}|"
    r"sk-[A-Za-z0-9_-]{12,}|AKIA[0-9A-Z]{16}|xox[baprs]-[A-Za-z0-9-]+)\b"
)
BEARER_RE = re.compile(r"\bBearer\s+[A-Za-z0-9._~+/=-]{8,}", re.IGNORECASE)
GITHUB_URL_RE = re.compile(
    r"^(?:https?|ssh)://(?:[^/@\s]+@)?github\.com[:/]([^/\s]+)/([^/\s]+?)(?:\.git)?/?$",
    re.IGNORECASE,
)
GITHUB_SCP_RE = re.compile(
    r"^(?:[^/@\s]+@)?github\.com:([^/\s]+)/([^/\s]+?)(?:\.git)?/?$",
    re.IGNORECASE,
)
FAIL_CONCLUSIONS = frozenset(
    {"FAILURE", "TIMED_OUT", "CANCELLED", "ACTION_REQUIRED", "STARTUP_FAILURE", "ERROR"}
)
FAIL_STATES = frozenset({"FAILURE", "ERROR"})
PENDING_STATUSES = frozenset(
    {"IN_PROGRESS", "QUEUED", "PENDING", "WAITING", "REQUESTED"}
)
PENDING_STATES = frozenset({"PENDING", "EXPECTED"})
PASS_CONCLUSIONS = frozenset({"SUCCESS", "NEUTRAL", "SKIPPED"})


def sanitize_line(text: str, max_len: int = 140) -> str:
    """Normalize UTF-8, strip control/bidi chars, redact inline secrets, and cap length."""
    safe = text.encode("utf-8", "replace").decode("utf-8")
    safe = HIDDEN_STRIP_RE.sub("", safe)
    cleaned = " ".join(CONTROL_SPACE_RE.sub(" ", safe).split())
    cleaned = HTTPS_CRED_RE.sub(r"\1[REDACTED]@", cleaned)
    cleaned = USERPASS_CRED_RE.sub(r"\1[REDACTED]@", cleaned)
    cleaned = QUERY_SECRET_RE.sub(r"\1[REDACTED]", cleaned)
    cleaned = ASSIGN_SECRET_RE.sub(r"\1[REDACTED]", cleaned)
    cleaned = TOKEN_RE.sub("[REDACTED:token]", cleaned)
    cleaned = BEARER_RE.sub("Bearer [REDACTED]", cleaned)
    if max_len <= 0:
        return ""
    if len(cleaned) <= max_len:
        return cleaned
    if max_len <= 3:
        return cleaned[:max_len]
    return cleaned[: max_len - 3] + "..."


def redact_remote_url(url: str) -> str:
    """Strip credentials, query parameters, and fragments from a remote URL."""
    raw = url.strip()
    if not raw:
        return ""
    if "://" in raw:
        parts = None
        host = None
        port = None
        try:
            parts = urlsplit(raw)
            host = parts.hostname
            port = parts.port
        except ValueError:
            host = None
            port = None
        if parts is not None and parts.scheme and host:
            host_fmt = f"[{host}]" if ":" in host else host
            netloc = f"{host_fmt}:{port}" if port is not None else host_fmt
            return f"{parts.scheme}://{netloc}{parts.path}"
        stripped = raw.split("?", 1)[0].split("#", 1)[0]
        return ANY_SCHEME_CRED_RE.sub(r"\1", stripped)

    base = raw.split("?", 1)[0].split("#", 1)[0]
    if "@" in base and ":" in base.split("@", 1)[1]:
        user_part, rest = base.split("@", 1)
        if user_part == "git":
            return f"git@{rest}"
        return rest
    return base


def parse_github_repo(remote_url: str) -> str | None:
    """Extract owner/repo from a GitHub HTTPS or SSH remote URL."""
    raw = remote_url.strip().split("?", 1)[0].split("#", 1)[0]
    if not raw:
        return None
    for pattern in (GITHUB_URL_RE, GITHUB_SCP_RE):
        match = pattern.match(raw)
        if match:
            owner, repo = match.group(1), match.group(2)
            if (
                not owner
                or not repo
                or owner in (".", "..")
                or repo in (".", "..")
                or owner.startswith("-")
                or repo.startswith("-")
            ):
                return None
            return f"{owner}/{repo}"
    return None


def _gh_env() -> dict[str, str]:
    env = {
        k: v
        for k, v in os.environ.items()
        if not k.startswith("GIT_") or k in GIT_KEEP_ENV
    }
    env["GH_PROMPT_DISABLED"] = "1"
    env["GH_PAGER"] = ""
    env["NO_COLOR"] = "1"
    return env


def _run_gh(args: list[str], cwd: Path, timeout: int = 15) -> tuple[int, str, str, bool]:
    try:
        proc = subprocess.run(
            ["gh", *args],
            cwd=str(cwd),
            env=_gh_env(),
            capture_output=True,
            text=True,
            shell=False,
            check=False,
            timeout=timeout,
        )
    except subprocess.TimeoutExpired:
        return 1, "", "", True
    except OSError:
        return 1, "", "", False
    return proc.returncode, proc.stdout, proc.stderr, False


def _classify_gh_error(stderr: str, stdout: str, timed_out: bool) -> str:
    if timed_out:
        return "timeout"
    msg = f"{stderr}\n{stdout}".lower()
    if "rate limit" in msg or "429" in msg or "secondary rate" in msg:
        return "rate-limited"
    if (
        "not logged" in msg
        or "authentication" in msg
        or "401" in msg
        or "bad credentials" in msg
        or "gh auth login" in msg
    ):
        return "not-authenticated"
    if (
        "could not resolve" in msg
        or "connection" in msg
        or "network" in msg
        or "tls" in msg
        or "timed out" in msg
    ):
        return "network-error"
    return "api-error"


def _run_gh_json(args: list[str], cwd: Path, timeout: int = 15) -> tuple[list | None, str | None]:
    rc, stdout, stderr, timed_out = _run_gh(args, cwd=cwd, timeout=timeout)
    if rc != 0:
        return None, _classify_gh_error(stderr, stdout, timed_out)
    try:
        data = json.loads(stdout)
    except json.JSONDecodeError:
        return None, "invalid-json"
    if not isinstance(data, list):
        return None, "invalid-json"
    return data, None


def _summarize_rollup(rollup: object) -> tuple[str, list[str]]:
    if not isinstance(rollup, list) or not rollup:
        return "none", []
    failing: list[str] = []
    seen_fail: set[str] = set()
    has_pending = False
    has_pass = False
    for entry in rollup:
        if not isinstance(entry, dict):
            continue
        conclusion = str(entry.get("conclusion") or "").upper()
        status = str(entry.get("status") or "").upper()
        state = str(entry.get("state") or "").upper()
        name = sanitize_line(str(entry.get("name") or entry.get("context") or "check"), 60)
        if conclusion in FAIL_CONCLUSIONS or state in FAIL_STATES:
            if name not in seen_fail and len(failing) < 5:
                seen_fail.add(name)
                failing.append(name)
        elif conclusion in PASS_CONCLUSIONS or state == "SUCCESS":
            has_pass = True
        elif (
            status in PENDING_STATUSES
            or state in PENDING_STATES
            or status == "COMPLETED"
            or (status and status != "COMPLETED")
        ):
            has_pending = True
    if failing:
        return "fail", failing
    if has_pending:
        return "pending", []
    if has_pass:
        return "pass", []
    return "none", []


def _comment_count(raw_comments: object) -> int:
    if isinstance(raw_comments, list):
        return len(raw_comments)
    if isinstance(raw_comments, int) and not isinstance(raw_comments, bool):
        return max(0, raw_comments)
    return 0


def _summarize_my_prs(rows: list) -> list[dict]:
    items = []
    for row in rows[:10]:
        if not isinstance(row, dict):
            continue
        check_state, failing = _summarize_rollup(row.get("statusCheckRollup"))
        items.append(
            {
                "number": row.get("number"),
                "title": sanitize_line(str(row.get("title") or ""), 120),
                "branch": sanitize_line(str(row.get("headRefName") or ""), 80),
                "draft": bool(row.get("isDraft")),
                "review_decision": sanitize_line(str(row.get("reviewDecision") or "NONE"), 32),
                "check_state": check_state,
                "failing_checks": failing,
                "comment_count": _comment_count(row.get("comments")),
                "updated_at": sanitize_line(str(row.get("updatedAt") or ""), 32),
            }
        )
    return items


def _summarize_review_requests(rows: list) -> list[dict]:
    items = []
    for row in rows[:10]:
        if not isinstance(row, dict):
            continue
        author = row.get("author")
        login = author.get("login") if isinstance(author, dict) else ""
        items.append(
            {
                "number": row.get("number"),
                "title": sanitize_line(str(row.get("title") or ""), 120),
                "author": sanitize_line(str(login or "unknown"), 60),
                "updated_at": sanitize_line(str(row.get("updatedAt") or ""), 32),
            }
        )
    return items


def _summarize_issues(rows: list) -> list[dict]:
    items = []
    for row in rows[:10]:
        if not isinstance(row, dict):
            continue
        labels_raw = row.get("labels")
        labels = [
            sanitize_line(str(lb.get("name") or ""), 32)
            for lb in (labels_raw if isinstance(labels_raw, list) else [])[:5]
            if isinstance(lb, dict) and lb.get("name")
        ]
        items.append(
            {
                "number": row.get("number"),
                "title": sanitize_line(str(row.get("title") or ""), 120),
                "labels": labels,
                "updated_at": sanitize_line(str(row.get("updatedAt") or ""), 32),
            }
        )
    return items


def _summarize_runs(rows: list) -> list[dict]:
    items = []
    for row in rows[:5]:
        if not isinstance(row, dict):
            continue
        items.append(
            {
                "id": row.get("databaseId"),
                "workflow": sanitize_line(str(row.get("workflowName") or ""), 60),
                "status": sanitize_line(str(row.get("status") or ""), 24),
                "conclusion": sanitize_line(str(row.get("conclusion") or ""), 24),
                "head_sha": sanitize_line(str(row.get("headSha") or ""), 12)[:8],
                "created_at": sanitize_line(str(row.get("createdAt") or ""), 32),
            }
        )
    return items


def collect_github(
    repo_root: Path,
    origin_url: str,
    default_branch: str,
    skip_gh: bool = False,
) -> dict:
    """Collect open PRs, review requests, assigned issues, and CI runs via gh."""
    if skip_gh:
        return {"status": "skipped", "reason": "--skip-gh"}
    slug = parse_github_repo(origin_url)
    if not slug:
        return {"status": "unavailable", "reason": "no GitHub origin remote"}
    if not shutil.which("gh"):
        return {"status": "unavailable", "reason": "gh not installed"}
    rc, _, _, timed_out = _run_gh(
        ["auth", "status", "--active", "--hostname", "github.com", "--no-refresh"],
        cwd=repo_root,
        timeout=10,
    )
    if timed_out:
        return {"status": "unavailable", "reason": "timeout"}
    if rc != 0:
        return {"status": "unavailable", "reason": "not-authenticated"}

    section_errors: dict[str, str] = {}
    branch = (default_branch or "main").strip() or "main"
    if branch.startswith("-"):
        branch = "main"

    my_prs_raw, err = _run_gh_json(
        [
            "pr",
            "list",
            f"--repo={slug}",
            "--author",
            "@me",
            "--state",
            "open",
            "--limit",
            "10",
            "--json",
            "number,title,headRefName,isDraft,reviewDecision,statusCheckRollup,updatedAt,comments",
        ],
        cwd=repo_root,
    )
    if err:
        section_errors["my_prs"] = err

    reviews_raw, err = _run_gh_json(
        [
            "pr",
            "list",
            f"--repo={slug}",
            "--search",
            "review-requested:@me",
            "--state",
            "open",
            "--limit",
            "10",
            "--json",
            "number,title,author,updatedAt",
        ],
        cwd=repo_root,
    )
    if err:
        section_errors["review_requests"] = err

    issues_raw, err = _run_gh_json(
        [
            "issue",
            "list",
            f"--repo={slug}",
            "--assignee",
            "@me",
            "--state",
            "open",
            "--limit",
            "10",
            "--json",
            "number,title,labels,updatedAt",
        ],
        cwd=repo_root,
    )
    if err:
        section_errors["assigned_issues"] = err

    runs_raw, err = _run_gh_json(
        [
            "run",
            "list",
            f"--repo={slug}",
            f"--branch={branch}",
            "--limit",
            "5",
            "--json",
            "databaseId,workflowName,status,conclusion,headSha,createdAt",
        ],
        cwd=repo_root,
    )
    if err:
        section_errors["default_branch_runs"] = err

    if len(section_errors) == 4:
        status = "error"
    elif section_errors:
        status = "partial"
    else:
        status = "ok"

    return {
        "status": status,
        "repo": slug,
        "default_branch": sanitize_line(branch, 80),
        "my_prs": _summarize_my_prs(my_prs_raw or []),
        "review_requests": _summarize_review_requests(reviews_raw or []),
        "assigned_issues": _summarize_issues(issues_raw or []),
        "default_branch_runs": _summarize_runs(runs_raw or []),
        "section_errors": section_errors,
    }
