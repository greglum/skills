---
name: local-offload
description: "Offload heavy logs, multi-file source reads, diffs, PR/issue JSON dumps, and UI captures to disk-first local model MCP tools with cited path:line packets and VRAM bounds. Findings stay advisory. Not for repo setup (agent-readiness), standalone code review (review-source, global-code-review), or UI layout audits (fit-surface)."
compatibility: Requires a disk-first local model MCP server (for example local Ollama/MLX or llama.cpp workers). Without live local models or when unreachable, continue directly in the parent harness and record offload skipped.
---

# Local offload

Keep raw logs, large diffs, full artifacts, and uncropped screenshots out of the primary frontier
context window by routing disk-reading pre-screening and summarization to local models.

## 1. Keep raw bytes off the wire

- Prefer **disk-first** MCP tools (passing file paths, globs, or git repo roots) over
  supplied-text tools that force the frontier model to read files and re-emit raw snippets as
  arguments.
- Apply **0-token deterministic filtering** before local inference: strip ANSI escape codes,
  passing test noise, consecutive duplicate lines, binary files, lockfiles, and resolved/bot PR
  comments.
- Cap returned MCP responses strictly (`<= ~1,500` tokens / `~6,000` characters) using typed
  structured JSON with verbatim `path:line` citations and an explicit `missing_context` list.

## 2. Select high-ROI offload tasks

Use local workers when one bounded packet saves substantial frontier input tokens:

1. **Test, build, and CI log distillation:** Run on failing logs `> 4 KB` to return clustered
   failure signatures, root-cause hints, and failing test/file locations.
2. **Multi-file map-reduce extraction:** Fan out across `> 3` files or `> 400` unfamiliar lines
   for one concrete question before reading exact target line ranges in the parent.
3. **Pre-review git diff triage:** Screen multi-file code diffs (`>= 2` files or `>= 60` changed
   lines) first so frontier review starts on the riskiest hunks and checks `missing_context`.
4. **Artifact digestion & diff drafts:** Distill saved PR/issue JSON threads or session transcripts,
   or draft initial commit messages, PR bodies, and fixture boundary cases from local diffs.
5. **Local screenshot QA & hybrid semantic search:** Screen UI captures (including before/after
   baselines and DOM/axe JSON summaries) or query an external local index before opening files.

Skip trivial single-file edits, pure prose fixes, or tasks whose exact answer already lives in
the parent context.

## 3. Govern memory, concurrency, and evidence

- Configure a **single hot weight pool** fitting cleanly under the workstation's GPU wired limit
  (leave macOS/display headroom; never co-host duplicate GGUF and MLX copies of the same large
  model).
- Query live loaded VRAM before loading heavy on-demand models, evict idle secondary models when
  headroom drops below threshold, and recycle dense models on unexpected KV-cache memory growth.
- Log **metadata-only telemetry** (tool name, model, duration, raw disk bytes vs returned bytes,
  estimated tokens saved, resident VRAM) without recording source code or prompt contents.
- Treat local findings as **advisory triage only**: parent agents must verify cited lines in source
  before editing and run all required repository checks and independent frontier reviews.
