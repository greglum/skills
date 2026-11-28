# Worst-case stress-test catalog

Select every row below that applies to the target component and inject values at the fixture
or mock boundary only.

## 1. Stress-test data catalog

### Names, scripts, and initials

| Case | Test input | What it breaks |
| --- | --- | --- |
| Compound hyphenated name | `Malgorzata Kowalczyk-Brzezinska`, `Jean-Baptiste Moreau-Lefevre` | Single-line headers, narrow cards, rigid container heights |
| Diacritics and tall scripts | `Nguyễn Thị Phương`, `Łukasz Żółć`, `สมชาย รัตนประเสริฐ` | Tight `line-height` with `overflow: hidden` clips ascenders and tone marks |
| CJK without word spaces | `高橋美咲`, `張偉` | Line-breaking rules (`word-break`), cramped narrow columns |
| RTL text | `علي المنصور` (plus mixed Latin ID or number alongside RTL copy) | Directional icons, margin/padding flips, mixed-direction ordering |
| Single-token short name | `Bo`, `Li`, `Q` | Avatar initials logic assuming 2 words, awkward whitespace |
| Suffixes and multi-part initials | `Dr. Arthur Pendelton III`, `R. J. Van Der Berg Jr.` | `.split(' ')[0][0]` produces wrong letters (`"DI"` or `"RJ"`) |
| Emoji-first display name | Leading multi-codepoint emoji cluster (`U+1F469 U+200D U+1F4BB`) + name | UTF-16 `.charAt(0)` or `[0]` slices half a surrogate pair (`U+FFFD`) |

For avatar initials, segment grapheme clusters with `Intl.Segmenter`, strip honorifics and
suffixes (`Jr`, `Sr`, `II`, `III`, `IV`, `PhD`) before taking first and last words, and fall
back to a generic icon when no letter cluster exists.

### Unbreakable strings and identifiers

| Case | Test shape | What it breaks |
| --- | --- | --- |
| Long unbreakable email | `"christopher.pendleton@" + "northern-logistics-holdings.example"` (64-char local + multi-label `.example`) | Horizontal overflow, squished sibling avatars, pushed-off trailing menus |
| Long URL with no spaces | `https://files.internal.example/v2/exports/quarterly_reconciliation_2026_11_final_signed_rev14.pdf` | Flex/grid columns without `min-width: 0` or `overflow-wrap: anywhere` |
| Opaque IDs and hashes | 64-char SHA-256 hex digest, UUID, long file path sharing prefix | End-truncation hides the unique suffix; horizontal overflow |
| Translated UI labels | German or Finnish button/badge labels (2x to 3x English length) | Fixed-width buttons clip text; status pills wrap onto two lines |

### Numbers, counts, and pluralization

| Case | Test input | What it breaks |
| --- | --- | --- |
| Zero and singular | `0`, `1` | `"0 member"`, `"1 members"`, unstyled empty badges |
| Multi-digit and grouped | `2`, `21`, `999`, `1,428`, `1,250,000` | Unformatted `1428`, table columns shifting width |
| Decimal and float drift | `0.00`, `19482.5`, `0.1 + 0.2` (`0.30000000000000004`), `-42.75` | Raw JS float leakage, missing currency precision, negative sign wrapping |
| Updating live numbers | Counter ticking between `8` and `9` or `99` and `100` | Proportional numerals cause horizontal jitter without `tabular-nums` |

Always format quantities with `Intl.PluralRules` (or locale message maps) and
`Intl.NumberFormat`, and style numeric columns or live counters with
`font-variant-numeric: tabular-nums`.

### Nulls, missing fields, dates, and timezones

| Case | Test input | What it breaks |
| --- | --- | --- |
| Missing optional text | `role: null`, `bio: undefined`, `title: ""`, `note: "   "` | Orphaned punctuation (like a lone `-` or `/` separator), collapsed row height |
| Invalid numeric values | `NaN`, `Infinity`, `null` in numeric slot | Literal `"NaN"` or `"undefined"` rendered in totals or KPI cards |
| Timezone and year rollover | `2026-12-31T23:59:59Z` in UTC-8 vs UTC+9, DST shift timestamp | Wrong calendar day, truncated long month names (`September`), wrapped dates |
| Past vs future timestamps | 5 seconds ago, 4 hours ahead, 4 years ago | Broken relative-time helpers showing negative minutes or verbose strings |

### Media and broken assets

| Case | Test input | What it breaks |
| --- | --- | --- |
| Unreachable image | `404` URL, blank `src: ""`, slow-resolving image | Native broken-image icon without `onError` fallback to initials or placeholder |
| Extreme aspect ratios | `1:6` tall portrait, `6:1` wide banner, `16x16` tiny bitmap | Stretched faces or logos without `object-fit: cover` (or `contain` for logos) |
| Transparent logo in dark mode | Dark monochrome PNG or SVG on dark surface | Invisible mark in dark theme without light backdrop or `currentColor` |

### Scale, latency, and escaping

| Case | Test input | What it breaks |
| --- | --- | --- |
| Unpaginated huge list | `1,000` to `2,500` items | Scroll stutter, high DOM count, frozen type-ahead filter, runaway sticky height |
| Slow async state | Delayed mock response (`2,500ms`) + rapid filter switch | Layout shift when loading state resolves, stale earlier response overwriting current view |
| Escaping and XSS strings | `<b>bold</b>`, `<script>alert(1)</script>`, `O'Reilly &amp; Co.`, `**md**` | Unsafe HTML injection (`dangerouslySetInnerHTML`) or double-escaped `&amp;amp;` |

## 2. Failure-signature CSS and JS fix matrix

| Symptom | Root cause | Fix |
| --- | --- | --- |
| Avatar or icon squishes into oval | Flex item allowed to shrink | `flex-shrink: 0` on avatar, icon, and fixed controls |
| Text overflows flex or grid track | Default `min-width: auto` blocks shrinking | `min-width: 0` on flex child (`minmax(0, 1fr)` on grid track) |
| Long email or URL exits box | No whitespace break opportunities | `overflow-wrap: anywhere` on the text element |
| Headings split mid-word arbitrarily | `word-break: break-all` breaks normal words | Replace with `overflow-wrap: anywhere` so breaks occur only when needed |
| Trailing action menu clipped off-row | Middle content takes full width | `min-width: 0` on middle column plus `flex-shrink: 0` on trailing action |
| Badge wraps onto two lines | Badge shrinks under pressure | `white-space: nowrap; flex-shrink: 0` on badge; allow sibling text to yield |
| Avatar floats centered on 3-line row | `align-items: center` on multi-line row | Use `align-items: flex-start` once text wraps across lines |
| Last list row cut mid-glyph | Fixed-height box without scroll cue | Add visible scrollbar or bottom fade mask and verify scroll behavior |
| Wrong initials or replacement glyph | Naive `.split(' ')[0][0]` indexing | `Intl.Segmenter` grapheme clusters, skip suffixes (`Jr`, `III`), fallback icon |
| Lone `-` or empty gap on null field | Separator rendered unconditionally | Guard separator on non-empty value, or omit the line cleanly |
| `"1 members"` or `"0 member"` | Hardcoded plural suffix | `Intl.PluralRules` or distinct singular, zero, and plural strings |
| Column digits misalign or jitter | Proportional numerals used | `font-variant-numeric: tabular-nums` |
| Literal `NaN`, `undefined`, or `1284` | Missing null guard and formatter | Null check with explicit placeholder plus `Intl.NumberFormat` |
| Translated button label overflows | Fixed CSS `width` on button | Use `min-width`, padding, and content sizing instead of fixed `width` |
| Vietnamese or Thai glyphs clipped | Tight `line-height` with `overflow: hidden` | Raise `line-height` or remove vertical clipping on text containers |
| Broken image icon or distorted crop | Missing error handler or object-fit | Add `onError` fallback to initials/icon and set `object-fit: cover` |
| Ellipsis hides full text forever | `text-overflow: ellipsis` with no reveal | Add focusable tooltip or `title`, plus full value in detail view |
| 1,000-row list lags on scroll | Full DOM rendered at once | Virtualize the list or paginate (note choice in `Decisions for you`) |
| Raw `<b>` or `&amp;amp;` visible | Missing or double-applied escaping | Escape once at render; never pass user strings to `dangerouslySetInnerHTML` |

## 3. Per-field overflow policy

Choose overflow behavior per field, never as a blanket component rule:

| Policy | When to use | Guardrails |
| --- | --- | --- |
| **Wrap** | Identifying text users must read in full (person names, primary item titles in detail views) | Two lines is usually clean; four or more lines means the column is too narrow or layout needs structural work |
| **End-truncate** | Secondary metadata whose start carries meaning (role, subtitle, message preview) | Always pair `text-overflow: ellipsis` with a keyboard-accessible tooltip or full detail view |
| **Middle-truncate** | Strings that differ at the end (versioned filenames, shared-domain emails, file paths, hashes) | End-truncation makes distinct items look identical; preserve head and tail characters |
| **Clamp** | Multi-line card summaries (`line-clamp-2` / `-webkit-line-clamp: 2` with `overflow: hidden`) | Keeps card grids even; make full text readable on expand or detail view |
| **Never-truncate** | Numbers, prices, counts, balances, and comparison dates | Widen the column, reflow labels, or stack metadata rather than cutting off digits |
