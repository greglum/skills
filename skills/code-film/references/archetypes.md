# Explainer Archetypes and Dual-Aspect Layout

## Three-act micro-structure

Keep short programmatic explainers legible and rhythmic across three clean visual beats:

1. **Act 1 (0% to 33% duration): Premise / Problem Setup**
   - Establish one visual metaphor and a short high-contrast eyebrow + headline (`<= 6` words).
   - Avoid multi-paragraph cards or competing gauges while the viewer orients.
2. **Act 2 (33% to 68% duration): Mechanism / Data Flow**
   - Animate the causal transition: packet travel, transformation matrix, pipeline step, or state change.
   - Pair visual movement with one concise subtitle line per beat (`<= 14` words).
3. **Act 3 (68% to 100% duration): Verified Outcome / Summary Lock**
   - Converge motion cleanly onto a verified state or metric grounded in checked artifacts.
   - Keep subtle motion active on trailing indicators to avoid unintended dead freezes past `0.60 s`.

## Dual-aspect safe zones

Every text box, HUD badge, and caption pill must stay completely inside `computeSafeZone(width, height, aspect)`:

| Aspect | Top | Bottom | Left | Right | Notes |
| --- | --- | --- | --- | --- | --- |
| `16:9` landscape | `8%` | `10%` | `6%` | `6%` | Keep captions in lower center inside safe band. |
| `9:16` portrait | `14%` | `max(35%, 220px)` | `6%` | `13%` | Protects mobile feed status bar, caption chrome, and right-edge action column. |

Never weaken `9:16` bottom clearance below `max(round(height * 0.35), 220)` pixels, even on compact viewports (`360x600`, `720x1280`, `1080x1920`).

## Readability and caption balance

- Prefer portrait split (`header` top band -> `visual` middle card -> `caption` lower safe floor) rather than horizontally squishing `16:9` two-column cards into `9:16`.
- Enforce minimum body font size `14 px` in automated layout checks and target `>= 20 px` at `720p`/`1080p` exports.
- Keep captions to `1` or `2` balanced lines (`minLineChars >= floor(0.45 * maxLineChars)`). Long 3-line walls fail pre-encode layout QA.
- Use crisp dark scrim pills (`rgba(8, 12, 24, 0.86)`) behind light captions so legibility never depends on background gradient luminance.

## Product-evidence choreography

When a code film showcases a software surface (type-to-product transition, spatial camera move, or cursor-led step), derive the title anchor, camera transform, pointer position, any loading state, and verified UI state from the same timeline time `t` using the product's own tokens and reconciled data. Check the press and settled result after seeking backward and forward, keep active labels legible at feed size, and use a real capture via `motion-film` when proving live behavior.
