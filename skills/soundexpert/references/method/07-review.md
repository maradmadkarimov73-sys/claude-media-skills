> Read when: a mix is rendered and leveled — before you tell the user it is done, and after every fix.

# 07 · Review — listen like a stranger, measure, fix, repeat

Two passes, then the checklist, then a self-critique. A review that finds
nothing on the first pass is a review that was not done.

## Pass 1 — the audience pass (no notes)

Watch the whole piece once at normal speed, start to finish, as the target
viewer on the target device (phone speaker for social, headphones for
trailers, TV for broadcast). If you cannot hear, read the render's
`placements`, the loudness numbers, and walk the timeline in order. Answer
in one line each:

1. Where did my attention go? Was it where the brief wanted it?
2. Which sound did I notice that I was not meant to notice?
3. Where did it feel empty or busy?
4. Did the hero land like a hero?

## Pass 2 — the checklist

Tick each line with evidence (a number, a timecode). Fix before moving on.

| # | Check | How | Pass |
|---|-------|-----|------|
| 1 | **Sync** | every hit's `sync_at_s` (from `se.py mix` placements) equals its moment `t`; spot-check with `se.py onsets` on the sfx stem | impacts 0 to −1 frame (sound may lead ≤ 2 f, never lag); whooshes peak −1…−2 f before cuts |
| 2 | **Density** | cues per 10 s at each weight vs the style's Density dial | inside the style band; ≥ 1 deliberate quiet beat per 20–30 s in long pieces |
| 3 | **Hierarchy** | at any instant, how many weight-1 cues sound? | ≤ 1 (≤ 2 if one is music) |
| 4 | **Masking** | where dx plays, do music/amb/sfx overlap the 1–4 kHz band? | dialogue intelligible on a phone; ducks present (validate warns if music does not duck) |
| 5 | **Clicks & fades** | every cut-into-file has a fade; every bed starts/ends with one; no hard end at project out | fades ≥ 2 ms on edits, ≥ 200 ms on beds; no click at loop points |
| 6 | **Repetition** | same file used ≥ 2× within 10 s? | each repeat varies pitch ±1–3 st, gain ±2 dB, or alternate file |
| 6b | **One-shot levels** | one-shots were peak-normalised before gain (`peak_norm_db` in `se.py mix` placements, or done in the tool) | no one-shot left at its raw generated level |
| 7 | **Loudness** | `se.py loudness mix.wav --platform <id>` | integrated within tolerance |
| 8 | **True peak** | same command | ≤ ceiling (−1 dBTP; −2 broadcast US/Netflix) |
| 9 | **LRA** | same command (pieces > 10 s) | within platform guide; social ≤ 8 LU |
| 10 | **Mono** | fold to mono (`ffmpeg -i mix.wav -ac 1 mono.wav`, measure) | integrated drops ≤ 3 LU; no element vanishes (phase) |
| 11 | **Phone speaker** | high-pass at 200 Hz, low-pass 8 kHz, listen/measure | hero still reads; body has harmonics > 150 Hz; dx intelligible |
| 12 | **Silence intent** | every `silence` moment is quiet (room tone, not zero mid-scene) | the drop is felt; no dead air by accident |
| 13 | **Head & tail** | first and last 0.5 s | no pop at 0; tail completes or fades before picture out |
| 14 | **Licence completeness** | `se.py validate` | every placed cue has `license.source` + `terms`; CC-BY carries `attribution`; credits text prepared |
| 15 | **Sheet integrity** | `se.py validate --strict` | exit 0 |
| 16 | **Export is the mix** | `se.py loudness <delivered file> --reference mix.wav` for every file handed over (muxed MP4, editor export, platform download) | `verified: true`; offset ≤ 10 ms; no window below 0.8 correlation |

Phone-speaker proxy render:
`ffmpeg -i mix.wav -af "highpass=f=200,lowpass=f=8000" phone.wav`.

## Self-critique (write it, briefly, before reporting)

Answer in the cue sheet's `notes` (three to six lines):

- The **weakest hero**: which cue, why (late, thin, generic, masked), the fix.
- The **sound a stranger would call fake**: replace or remove it.
- The **one cut** that would improve it. Cut at least one cue per review
  unless the density is already below the style band. Fewer, better.
- What I **could not verify** (no listening device, approximate dialog
  gating, detector-only moments).

Rate each hero 1–5 on: sync, fit to intent, layering (transient+body+tail),
level. Anything below 4 gets a fix or an explicit "accepted because…".

## Fix loop

1. Fix the worst item first (sync > masking > hierarchy > loudness > polish).
2. Re-render, re-measure. Loudness numbers from before a change are void.
3. Stop when the checklist passes and the self-critique has no item below 4
   that you can still fix. Two loops is normal; five means the treatment is
   wrong — go back to Treat for that moment.

## Report and hand-off

- Flip reviewed cues to `approved` only after the user agrees; until then
  they stay `leveled`.
- Report in two or three sentences: what you made, cue count, measured
  integrated / true peak, and one thing you want their reaction on.
- Their answer feeds the profile → `references/learn/learning.md`.

## Sources

Sync tolerances: craft/sync.md (ITU-R BT.1359; detectability asymmetry).
Mono/phase and device checks: standard post-production QC (Netflix QC
guidance, EBU Tech 3343). Loudness: mix/loudness-targets.md. Details in
research/mix.md.
