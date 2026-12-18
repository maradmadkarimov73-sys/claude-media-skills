> Read when: saving sourced/generated sounds into a project or building the user's reusable personal library (folders, names, metadata, dedup).

# Organising sounds

## Project folder (per piece)

```
<project>/
  soundexpert.cues.json
  audio/
    sfx/        c03_METLImpt_Pipe Hit Heavy Close_FS523456.wav
    amb/        c20_AMBUrbn_Night Street Light Traffic_GDC26.wav
    ui/         c07_UIClick_Soft Tick Plastic_SE_proc.wav
    music/      c40_MUSC-Bed_Lofi Bed 90bpm_Epidemic-ES12345.wav
    gen/        raw generator takes (all variants, untouched)
    rec/        own recordings, raw
    _orig/      untouched downloads (mp3/flac/zip) when converted
    _licences/  licence PDFs / screenshots for paid or unusual terms
  renders/      se.py mix outputs, stems
```

- Filename = `<cueId>_<UCS name>.wav` (UCS: `search-vocabulary.md`). The cue id prefix
  makes the cue sheet ↔ file link obvious and survives re-sorting.
- Format: 48 kHz, 24-bit WAV for video; keep 44.1 kHz only if the whole project is
  44.1. Mono for point sources, stereo for beds/music.
- Paths in the cue sheet are project-relative (`audio/sfx/...`), never absolute.
- Never overwrite a raw take; edits get a new file (`..._edit.wav`) or live in the cue
  as `trim`, `gain_db`, `pitch_semitones`, fades.

## Personal library (grows across projects)

Location: `~/SoundLibrary/` (or the user's existing library root — ask once, store the
path in the taste profile).

```
~/SoundLibrary/
  _inbox/                  new files land here; processed weekly or after each project
  UCS/<CATEGORY>/<CatID>/  e.g. UCS/DOORS/DOORWood/DOORWood_Heavy Oak Slam_SE_FS523456.wav
  _packs/<vendor>/<pack>/  bought/bundled libraries kept intact (do not rename vendor files)
  _favourites.tsv          path<TAB>role<TAB>tags<TAB>rating<TAB>projects-used
  library.tsv              the index (below)
```

Promote a file from a project to the library when the user kept it **and** it is
reusable (not a one-off designed composite tied to one shot). Generated and procedural
sounds belong here too — tag them `gen:<tool>` or `proc`.

## Metadata to embed

Embed into the WAV so it survives copying (BWF `description` / RIFF INFO):

```bash
ffmpeg -i in.wav -c copy \
  -metadata title="Heavy Oak Door Slam Close Up" \
  -metadata comment="UCS=DOORWood; src=freesound:523456; lic=CC0; by=jsmith; tags=door,wood,slam,close" \
  -metadata artist="jsmith" -metadata date="2026-12-08" out.wav
ffprobe -v error -show_entries format_tags out.wav     # read back
```

Minimum fields: UCS CatID, FXName, source + id, licence terms, author, attribution
text if any, date. Pro tools (Soundminer, BaseHead, Soundly) read BWF/iXML; plain
`comment` is read by everything.

## Index

Rebuild `library.tsv` after adding files (script in `libraries.md` → "Local libraries").
Search = `grep -i` on CatID + words. For larger libraries the user may already run
Soundly, BaseHead or Soundminer — search there by CatID when present; they index
UCS fields natively.

## Dedup

1. **Exact duplicates**: hash the audio stream, not the file (metadata differs):
   ```bash
   ffmpeg -v error -i f.wav -map 0:a -f md5 -      # MD5 of decoded audio
   ```
   Same MD5 → keep the copy with the richest metadata/UCS name, delete or link others.
2. **Near duplicates** (same sound, different format/gain/trim): same duration ±0.05 s
   and same source id in metadata → keep the highest sample rate/bit depth.
3. Freesound: one sound id = one file. Store `FS<id>` in SourceID so re-downloads
   collide by name.
4. Never dedup across `_packs/` vendor folders — licence proof depends on the intact pack.

## Licence hygiene

- `lic=` in the comment field of every library file. Files without it go to
  `_inbox/unknown-licence/` and are never used in commercial work.
- NC/personal-only files: put `NC` in the FXName or a `_NC/` subfolder so they cannot
  slip into client work.
- Keep a `_licences/` folder per vendor pack with the EULA text and the receipt date.

## Variations

Store variations of one sound together with a numeric suffix:
`FEETHmn_Sneaker Concrete Walk_SE_Rec01_01.wav` … `_08.wav`. Build needs 3+ variations
for anything that repeats (footsteps, UI clicks, hits).
