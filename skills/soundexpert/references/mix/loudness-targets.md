> Read when: setting `project.platform` / `project.loudness`, or checking a measured mix against its delivery spec.

# Loudness targets by platform

Every number here is **integrated loudness (ITU-R BS.1770-4/-5, K-weighted,
gated)** unless the row says otherwise. `se.py loudness --list-platforms`
prints the same table as JSON; `se.py mix` and `se.py loudness --platform`
use it. The id column is the value for `project.platform`.

## The table

| id | Plays on | Integrated | True peak max | LRA guide | Measured how | Source |
|----|----------|-----------|---------------|-----------|--------------|--------|
| `youtube` | YouTube long-form | −14 LUFS | −1 dBTP | — (≤ 15 for phones) | programme | YouTube normalises down only to ≈ −14; quieter mixes are not raised [1][2] |
| `youtube-shorts` | Shorts | −14 LUFS | −1 dBTP | ≤ 8 LU | programme | as YouTube; phone speaker first |
| `tiktok` | TikTok | −14 LUFS | −1 dBTP | ≤ 8 LU | programme | **no published spec**; −14 is cross-platform practice [3] |
| `instagram` | Reels, Stories | −14 LUFS | −1 dBTP | ≤ 8 LU | programme | **no published spec** (Meta) [3] |
| `facebook` | Facebook feed video | −14 LUFS | −1 dBTP | ≤ 8 LU | programme | **no published spec** (Meta) |
| `spotify` | Spotify (music, video podcasts) | −14 LUFS | −1 dBTP (−2 if master is louder than −14) | — | programme | Spotify for Artists [4] |
| `apple-music` | Apple Music (Sound Check) | −16 LUFS | −1 dBTP | — | programme | Apple Digital Masters guidance [5] |
| `podcast` | Apple Podcasts, most hosts | −16 LUFS (±1) | −1 dBTP | ≤ 8 LU | programme | Apple Podcasts spec; AES TD1008 distribution −16…−20 [6][7] |
| `web` | web films, site/app video, embeds; **default** | −17 LUFS | −1.5 dBTP | ≤ 12 LU (check it) | programme | tested default on real AtomCut web films; inside AES TD1008 −16…−20 |
| `broadcast-ebu` | European TV/radio | −23 LUFS (±0.5; ±1 live) | −1 dBTP | ≤ 20 LU (Tech 3343 guide) | programme | EBU R 128 (2023) [8] |
| `broadcast-atsc` | US TV | −24 LKFS (±2) | −2 dBTP | — | programme (dialog-anchored) | ATSC A/85:2013, CALM Act [9] |
| `netflix` | Netflix and dialog-gated streamers | −27 LKFS (±2) **dialog-gated** | −2 dBTP | — | dialogue only (BS.1770-1 dialog gating) | Netflix Sound Mix Specs [10] |
| `streaming` | other OTT (Amazon, Disney+, Max…) | −24 LKFS (±2) | −2 dBTP | — | programme or dialog per spec sheet | partner specs vary; check the sheet [11] |
| `cinema` | theatrical | **none** — mix at calibrated monitor level (85 dB SPL C, −20 dBFS pink per screen channel) | −1 dBTP | — | by ear at calibration | SMPTE RP 200 / Dolby practice; `se.py` renders previews at −27 LUFS [12] |
| `game-console` | PlayStation, Xbox, PC, Switch docked | −24 LUFS (±2) | −1 dBTP | ≤ 20 LU | ≥ 30 min representative play | Sony ASWG-R001; IASIG/GANG IESD [13][14] |
| `game-handheld` | Switch handheld, PS portable, Steam Deck | −18 LUFS (±2) | −1 dBTP | ≤ 15 LU | representative play | ASWG-R001 portable [13] |
| `game-mobile` | iOS/Android games | −16 LUFS (±2) | −1 dBTP | ≤ 12 LU | representative play | GANG IESD mobile (Sony portable −18) [14] |
| `ui` | in-app/OS interface sounds | **per sound**, not integrated: max momentary ≈ −20 LUFS, set matched ±1 LU | −3 dBTP | — | max momentary per file | practice; no standard [15] |

Tolerance: when a spec gives none, aim inside ±1 LU. `se.py` checks ±tolerance.

## How to use it

1. Pick the id from where the piece plays **first**. One master per id; do
   not reuse a −14 master for broadcast (9 LU too hot) or a −24 master for
   TikTok (sounds weak next to every other clip; platforms rarely turn up).
2. Several platforms, one file: master to the **quietest** target that
   normalises down only (−14 for YouTube/TikTok/Instagram together); deliver
   separate masters for broadcast/streaming/games.
3. Write it: `project.platform`, and `project.loudness` only to override
   (a client spec sheet wins over this table).
4. Measure the rendered file, never the timeline: `se.py loudness mix.wav
   --platform <id>` (exit 1 = out of spec).

## Rules that change decisions

- **Dialog-gated platforms** (`netflix`, many OTT): the number is measured on
  speech only. Music and effects can be louder around it. Set dialogue to
  −27 LKFS and mix everything else relative to it; check by measuring the
  `dx` stem (`se.py mix … --stems`) as a proxy. A full-programme −27 is
  usually wrong (too quiet dialogue under loud action, or vice versa).
- **Normalising platforms turn loud mixes down, not quiet ones up** (YouTube
  turns down only; Spotify raises only within true-peak headroom). Mixing
  louder than target buys nothing but crushed transients.
- **True peak, not sample peak.** Lossy encoders (AAC, Opus) add 0.5–1 dB of
  inter-sample overs; −1 dBTP is the floor for any lossy delivery, −2 for
  high-dynamic content and broadcast US.
- **Short files** (< 0.4 s) have no integrated value; < 10 s have no
  meaningful LRA. Judge stings and UI sounds by `max_momentary_lufs`.
- **EBU R 128 s1 (shorts, ads, promos)**: integrated −23 still, plus max
  short-term loudness ≤ −18 LUFS (+5 LU). Use it for any spot < 2 min on TV.
- **Phone speakers** reproduce little below 150–200 Hz; mobile-first rows
  carry a narrow LRA so quiet passages stay audible on a bus.
- **Games**: the target is the whole game in play, not one asset. Assets are
  levelled relative to the dialogue/music anchors (see `leveling.md`).

## Sources

[1] YouTube Help, "Volume normalization / stable volume"; productionadvice.co.uk/youtube-loudness. [2] Shepherd, "How loud?" productionadvice.co.uk/how-loud.
[3] No official TikTok/Meta spec found (Dec 2026); forasoft.com "LUFS targets per platform 2026".
[4] support.spotify.com/artists/article/loudness-normalization. [5] Apple, "Apple Digital Masters" (Sound Check −16).
[6] Apple Podcasts audio requirements (−16 ±1, −1 dBTP). [7] AES TD1008 (2021), productionadvice.co.uk/td1008.
[8] EBU R 128 v5 (2023), Tech 3341, 3342, 3343, R 128 s1. [9] ATSC A/85:2013.
[10] backlothelp.netflix.com "Netflix Sound Mix Specifications & Best Practices". [11] vendor sheets (Amazon, Disney+).
[12] SMPTE RP 200; Dolby cinema calibration. [13] Sony ASWG-R001 (via Audiokinetic "Mastering a game with Wwise"). [14] IASIG/GANG "IESD Mix Ref Levels v03.02".
[15] Apple HIG / Material sound guidance (relative, no LUFS). Full notes: research/mix.md.
