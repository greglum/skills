# Sources and Adaptation Notes

## Upstream provenance (November 27, 2026)

- Adapted from MIT-licensed `scenario-labs/skills` (`v0.63.0`, commit `3c4d18cd0be2e5280a5accebfeef9ddc98b9a15b`, checked 2026-11-27):
  - `skills/scenario-inspiration/SKILL.md`, `references/`, and `scripts/wildcard.py`
  - `skills/scenario-brand-kit/SKILL.md`
- **Local adaptation choices:**
  - Removed all Scenario MCP, cloud collection, and hosted generation tool calls so the workflow works completely locally across SVG, HTML/CSS, Blender, image, or film pipelines.
  - Extended `scripts/wildcard.py` with `--exclude-clusters` for iterative pruning after a first divergence round while keeping pure Python standard library execution and deterministic `--seed` replay.
  - Added automated stdlib unit tests in `scripts/test_wildcard.py`.

- Added copyright-safe moodboard intake guidance in Phase 4 informed by Google Gemini DemoLab's Apache-2.0 `nano-banana-parallax` (`482f4ef`, observed 2026-12-08; original synthesis only).

## Recheck trigger

- Re-check if additional creative facets, cluster pools, or downstream spec consumers (`web-app-design`, `svg-illustration`, `video-color-grade`) add structured JSON export fields for brand specs.
