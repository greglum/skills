# Portable Music and Audio Library Standard

Follow this layout so tracks work identically across local agent workflows, `qmd` MCP search, DAWs,
Soundly/Sononym/ADSR Sample Manager, and cloud object storage (`rclone`, Cloudflare R2, S3, GCS).

## Directory layout (`$AUDIO_LIBRARY_DIR` / `~/AudioLibrary`)

```text
~/AudioLibrary/
├── README.md                                  # Quick commands + rclone remote setup
├── CREDITS.md                                 # Auto-maintained license attribution table
├── .rcloneignore                              # Excludes OS clutter and transient scratch files
├── cards/                                     # Tiny Git-friendly Markdown cards (indexed by QMD)
│   └── MUSLofi_SunlitLanai84bpm_GL_KURO01.md
└── audio/                                     # Binary audio tree synced via rclone to R2/S3/GCS
    └── MUSLofi/
        └── MUSLofi_SunlitLanai84bpm_GL_KURO01/
            ├── MUSLofi_SunlitLanai84bpm_GL_KURO01.flac
            ├── MUSLofi_SunlitLanai84bpm_GL_KURO01.m4a
            ├── stems/
            │   ├── bass.flac
            │   ├── drums.flac
            │   ├── keys.flac
            │   ├── melody.flac
            │   └── ukulele.flac
            ├── recipe/
            │   └── render.py
            └── qa/
                ├── audit.json
                └── sheet.png
```

Why separate `cards/` from `audio/`:
- `cards/*.md` is pure UTF-8 text (1 to 2 KB per track) that versions cleanly in Git and indexes
  natively in `qmd` without binary bloat.
- `audio/` contains lossless 24-bit / 48 kHz FLAC masters (~45% smaller than WAV with full native
  Vorbis metadata tags) plus stems and QA sheets, ready for `rclone sync` to Cloudflare R2 (zero
  egress fees), AWS S3, or Google Cloud Storage.
- **Avoid SQLite database sync across consumer drives** (iCloud Drive "Optimize Storage" or Google
  Drive "Stream files" can evict audio files into cloud stubs or corrupt SQLite WAL locks). Keep
  canonical playback files local and sync `audio/` explicitly via `rclone`, `aws`, or `gcloud`.

## Universal Category System (UCS) IDs and filenames

Adopt UCS naming (`CatID_TitleSlug_CreatorID_SourceID`) so alphabetical Finder and DAW sorting
groups similar musical beds together:
- Example music category prefixes (`ucs_catid`):
  - `MUSLofi`: chillhop, island reggae lo-fi, study beats
  - `MUSAmb`: atmospheric pads, underscore, spatial installations
  - `MUSElec`: upbeat synth, tech explainers, product demos
  - `MUSAcous`: guitar, ukulele, solo piano, acoustic ensembles
  - `MUSFilm`: cinematic cues, risers, orchestral beds
- Match the track `id`, Markdown card filename (`cards/<id>.md`), master filename (`<id>.flac`), and
  Vorbis `UCS_CATID` tag (`MUSLofi`).

## Embedded Vorbis / FLAC metadata tags

`music_library.py register` embeds standard Vorbis comments directly inside every registered `.flac`
master so external sample managers and DAWs read them even without `cards/`:
- `TITLE`, `GENRE`, `BPM`, `INITIALKEY`, `MOOD`, `LICENSE`, `COPYRIGHT`, `UCS_CATID`,
  `LOOP_START`, `LOOP_END`, `COMMENT`

## Markdown card YAML frontmatter schema

All fields below sit in the YAML frontmatter of `cards/<id>.md` (search indexes only the structured
frontmatter metadata fields, never raw prompt/attribution prose):
- Identity: `id`, `ucs_catid`, `title`, `created_at`, `sha256`
- Musical classification: `genre`, `subgenre`, `moods`, `instruments`, `tags`, `recommended_uses`,
  `bpm`, `key`, `time_signature`, `duration_s`
- Looping and files: `loopable`, `loop_start_s`, `loop_end_s`, `files` (relative POSIX paths inside
  `audio/`), `stems` (relative POSIX paths inside `audio/.../stems/`)
- Audio QA: `loudness_lufs`, `true_peak_dbtp`, `lra_lu`
- Provenance and rights: `generator_engine`, `generator_prompt_or_recipe`, `license`,
  `commercial_use_cleared`, `attribution`

Accepted `license` values:
- Cleared options: `original-owned`, `CC0-1.0`, `CC-BY-4.0` (requires non-empty `attribution`),
  `royalty-free-commercial`, `ai-local-cleared`
- Restricted options (must set `commercial_use_cleared: false`): `personal-study-only`,
  `CC-BY-NC-4.0`, `CC-BY-SA-4.0`

## QMD and rclone setup

Index `cards/` once in `qmd`:

```sh
qmd collection add ~/AudioLibrary/cards --name audio-library --mask "**/*.md"
qmd context add qmd://audio-library/ "Curated UCS audio library cards (moods, BPM, key, license clearance, relative FLAC paths)"
qmd update
```

Sync `audio/` to S3-compatible object storage (Cloudflare R2 example, zero egress fees):

```sh
rclone sync ~/AudioLibrary/audio r2:audio-library/audio --exclude-from ~/AudioLibrary/.rcloneignore --progress
```
