# Overlay Payload Schema

`render_overlay.py` accepts a single JSON file per overlay layer. Provide either
`text_template` (styled box layer) or `html_template` (arbitrary HTML/CSS layer),
never both.

## Shared fields

| Field | Type | Constraints |
| --- | --- | --- |
| `variables` | list of `{key, value}` | Duplicate keys are an error. Values may be strings, booleans, lists, or objects (stringify numbers at top level) |
| `canvas_width` | integer | 1 to 8192 |
| `canvas_height` | integer | 1 to 8192 |

## Strict Mustache rules

- Every top-level `{{name}}` is checked before rendering and raises `MissingVariableError` if missing from `variables`.
- `{{name}}` HTML-escapes values (`&`, `<`, `>`, `"`, `'`). Use `{{{name}}}` or `{{&name}}` to emit raw HTML/characters intentionally.
- Sections (`{{#items}}...{{/items}}`), inverted sections (`{{^flag}}...{{/flag}}`), and comments (`{{! note }}`) follow standard Mustache scoping. Keep strict-checked copy at the top level outside sections.

## Text layer (`text_template`)

| Field | Default | Rules |
| --- | --- | --- |
| `text_template` | required | Non-empty Mustache string; preserves newlines |
| `font_family` | | Mutually exclusive with `font_url`. Valid characters: `[A-Za-z0-9 +\-']` (max 64) |
| `font_url` | | `https://` or `data:` font file URL (`.woff2`, `.ttf`, `.otf`) |
| `system_font` | `false` | When `true` (or `--no-google-fonts`), skips external Google Fonts links and uses local/system fonts |
| `font_weight` | `400` | One of `100..900` |
| `font_style` | `normal` | `normal` or `italic` |
| `size` | required | 4 to 2048 px |
| `color` | `#000000` | `#RRGGBB` hex |
| `align` | `left` | `left`, `center`, or `right` |
| `bbox` | required | Single-item list `[{"x": int, "y": int, "w": int, "h": int}]` fitting inside the canvas |
| `line_height` | `1.2` | 0.5 to 4.0 multiplier |
| `letter_spacing` | `0.0` | -1000 to 1000 px |
| `overflow` | `wrap` | `wrap`, `clip`, or `shrink` (DOM binary search in `[4, size]`; fails if even 4 px overflows) |

## Rich layer (`html_template`)

| Field | Default | Rules |
| --- | --- | --- |
| `html_template` | required | HTML body fragment (Mustache) |
| `css` | `null` | Appended after `html, body { margin:0; padding:0; background: transparent; }` |
| `device_scale_factor` | `1.0` | 0.5 to 4.0 retina scale multiplier |
| `allowed_url_prefixes` | `[]` | `https://` origins without `@` or `..` permitted without stderr warning |

## PNG payload embedding

Every rendered PNG carries its compact ASCII payload JSON inside a PNG `tEXt`
chunk with keyword `text-overlay:payload`. Run:

```sh
python3 -B -I scripts/render_overlay.py --inspect path/to/overlay.png
```
