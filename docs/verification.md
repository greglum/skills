# Verification and limitations

## Run the checks

From the clone's root:

```bash
sh scripts/verify.sh
```

This runs the catalog validator, installer and validator tests, and every bundled
Python and JavaScript test suite. Python 3.10+ and Node.js 18+ must be on PATH.
The diagram generator uses Node; media helpers use FFmpeg/ffprobe when exercised
against real media. Optional browser, graphics, document and provider tools are
listed in the selected skill. No provider call or dependency install is part of
this command. Tests use local fixtures and mocked boundaries where appropriate.

The optional repository pre-commit hook adds a staged secret scan and requires
Gitleaks. Keep any existing global hook policy; run these checks
manually or integrate them through the hook owner instead of replacing it blindly.

For a local snapshot secret scan with an installed Gitleaks:

```bash
gitleaks dir . --redact --no-banner
```

For existing Git history, use `gitleaks git . --redact --no-banner`.
A clean scan does not establish the absence of private names or all sensitive data.
The validator also reads a local private-name list when configured, and reports
when that check is skipped. Keep that list outside the clone.

## Local delivery

Custom GitHub Actions are retired while this repository has no Actions budget.
The old Check definition is retained in `docs/archived-workflows/check.yml`,
outside the active workflow directory. Keep dependency updates enabled. Do not
silence failed validation or post unconditional success to make a PR mergeable.

After committing and pushing the final PR head, use a clean checkout:

```bash
python3 scripts/local-ci.py
```

This requires GitHub CLI authentication with status-write access, Python, Node,
and Gitleaks. It posts `local-ci` pending before validation, scans the snapshot
and branch commits for secrets, and runs `sh scripts/verify.sh`. Only a real pass
on unchanged source, head and base can post success. Failed checks post failure;
interruption or unavailable tools post error when the process can handle the
signal. A killed machine can leave pending, which blocks merge. Status publication
failure exits nonzero. Treat unavailable checks separately from source failures.
Logs and an exact-head result stay under `${XDG_STATE_HOME:-~/.local/state}/skills-ci`
in a private directory per attempt. Retain its printed path with the review.

Require this context in main protection after proving its producer on a transition
PR. Enforce administrators and PRs, prohibit force pushes/deletion, and keep the
independent source, license and privacy review. Legacy statuses trust credentials
with status-write access; they do not isolate untrusted code. Keep credentials on
trusted machines. The merge guard checks the latest status writer is `greglum`.

For already-authorized and independently reviewed work, refresh main, review the
final head and relevant base changes, then run:

```bash
python3 scripts/merge-local-ci.py <pr> <reviewed-head-sha> <reviewed-main-sha>
```

It uses an ordinary squash merge with exact-head matching and never changes
protection or bypasses it. It rejects observed main changes and checks the merge
parent afterward. A racing base update is not atomic with merge; inspect that
delta before dependent delivery. New source changes invalidate affected evidence.
After merge, fast-forward the clean installed main checkout; preserve existing
skill links and conflicting local work. Do not reinstall the whole catalog.

Restoring hosted checks needs a deliberate reviewed policy change: restore the
archived definition, re-enable that specific workflow, and prove the expected
gate before changing protection. Budget recovery alone does not switch delivery.

## What the checks establish

| Evidence | Supports | Does not establish |
| --- | --- | --- |
| Catalog validator | Bundle structure, invocation metadata, portability rules, relative links | Native automatic skill selection or successful execution |
| Installer tests | Link, archive and conflict behavior on temporary directories | Every operating system or an existing user's installation |
| Bundled tool tests | The cases asserted by each suite | Every input, optional integration or real-media result |
| Supplied-skill trial | Behavior on its recorded task, model and environment | General superiority over a no-skill control |
| Source or license note | The recorded source and its stated reuse boundary | Current service terms or a license for linked assets |

Use the destination project's source, runtime and human checks for the result you intend
to deliver. These catalog checks do not measure general productivity, model quality or
production readiness.
