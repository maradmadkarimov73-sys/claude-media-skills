> Read when: cues are placed (status `placed`) and you must set gains, buses, ducking and the final loudness — after Build, before Review.

# 06 · Level — gain stage, balance, duck, normalise, limit, measure

The order is fixed. Each step assumes the one before is done; skipping ahead
(normalising a mix whose balance is wrong) wastes a pass.

```
1 buses → 2 clip gain → 3 anchor → 4 role balance → 5 ducking → 6 EQ/masking
→ 7 bus check → 8 loudness gain → 9 true-peak limit → 10 measure → status: leveled
```

## 1. Buses

Every cue lands on exactly one bus. Default by role (what `se.py mix` does
when `cue.bus` is absent):

| Bus | Roles | Job |
|-----|-------|-----|
| `dx` | `dialogue` (VO, lines, walla that must be understood) | intelligibility; the anchor when present |
| `music` | `music` | emotion, pace |
| `sfx` | `hard-fx`, `foley`, `ui`, `whoosh`, `riser`, `impact`, `stinger`, `design` | events |
| `amb` | `ambience` | place; glue between cuts |

Override with `cue.bus` only for a reason (a musical stinger that must duck
with the score → `music`). Write `buses[]` entries only for buses that need a
gain or a duck.

## 2. Clip gain — make sources comparable

Library and generated files arrive at random levels (generated one-shots
swing 20 dB or more between takes). Before balancing:

1. **Peak-normalise every one-shot to −1 dBFS** (sample peak). `se.py mix`
   does this by default for every cue that has no `duration_s` and is not
   music, ambience or dialogue; it reports the applied `peak_norm_db` per
   placement (`--no-peak-normalize` turns it off). In another tool, normalise
   the clip (or the file) before you touch its fader.
2. Beds (music, ambience, dialogue) are not peak-normalised: measure them
   (`se.py loudness <file>` → `integrated_lufs`) and set `gain_db` = role
   level − measured level.
3. Now `gain_db` means "where it sits", not "how loud the file was": a
   one-shot at `gain_db −6` peaks at about −7 dBFS before the master gain.
   Peaks are not loudness: a sharp click and a long boom both peaking at
   −1 dBFS differ by 10 LU or more. Fine-tune by ear or by
   `max_momentary_lufs` against §4.

## 3. Pick the anchor

One element is the reference everything else is set against:

- Dialogue/VO present → **dx is the anchor**, at the platform target
  (short-term loudness of speech ≈ integrated target).
- No dialogue, music-led (promo, trailer, motion graphics) → **music bed** is
  the anchor at target.
- No dialogue, no music (UI demo, foley-only, nature) → **ambience + the
  weight-2 events** set the floor; the hero sits above it.

## 4. Role balance (relative to the anchor, in LU)

Measured as the element soloed, max momentary (events) or short-term (beds).
"T" = platform target, e.g. −14. Practitioner ranges, not standards.

| Element | Level vs T | Notes |
|---------|-----------|-------|
| Dialogue / VO | T (short-term, ±2) | never below; if speech is masked, cut others, don't push dx |
| Hero impact / stinger (weight 1) | T +3 … +6 momentary | the loudest moment; one at a time; preceded by a dip (see silence-and-dynamics) |
| Support FX (weight 2) | T −2 … +2 momentary | whooshes, transitions, key foley |
| Texture FX (weight 3) | T −8 … −14 momentary | ticks, cloth, small foley; felt, not heard |
| UI clicks/pops in video | T −6 … −10 momentary | short; a set must match each other ±1 LU |
| Music, no dialogue | T −1 … 0 short-term | the anchor; leave 3–6 LU of headroom for heroes |
| Music under dialogue | T −10 … −15 short-term | via ducking (§5), not by riding the whole bed down |
| Ambience bed | T −12 … −20 short-term | barely conscious; audible when it stops |
| Ambience under dialogue | T −18 … −24 | duck 3–6 dB more |
| Room tone / silence beat | T −30 … −40 | never digital zero inside a scene |

Then by ear (or by reading the mix): hero > support > texture must be
audible as three distinct steps. If two weight-1 events overlap, one gets
−6 dB, shorter, or cut (SKILL hard rule).

## 5. Ducking

Ducking is how background stays full between lines and gets out of the way
during them. Write it on the bus that dips:

```json
"buses": [
  {"id": "music", "duck": {"under": ["dx"], "depth_db": -10, "attack_ms": 150, "release_ms": 500}},
  {"id": "amb",   "duck": {"under": ["dx"], "depth_db": -4,  "attack_ms": 200, "release_ms": 800}}
]
```

Defaults that work: music under dx −8 … −12 dB; ambience under dx −3 … −6;
music under a hero sfx −3 … −6 for ≤ 300 ms (only if the hit gets lost).
Attack 50–200 ms, release 300–800 ms (shorter for fast cutting, longer for
drama). `se.py mix` starts the dip `attack_ms` *before* the key cue, so the
bed is already down when the first word lands. Depth, timing and the
signal-following alternative: `references/mix/ducking-sidechain.md`.

## 6. EQ and masking

Only where two things fight: carve the background, never the anchor.
Dialogue presence 1–4 kHz; give it 2–4 dB of room in music/amb. Details:
`references/mix/eq-and-masking.md`. In plain ffmpeg there is no per-cue EQ in
the cue sheet; choose or pre-process files instead, and note it in `cue.note`.

## 7. Bus check

Solo each bus, listen (or measure) for: clicks at edits, a bus that is
louder than its role, a bed that ends early. Bus `gain_db` is for fixing a
whole family at once (all sfx 2 dB hot), not for per-cue errors.

## 8–9. Loudness gain, then true-peak limit

1. Render. `se.py mix cues.json -o mix.wav` measures the pre-master, applies
   one gain to reach the integrated target, and only if the true peak would
   then exceed the ceiling, runs a 4× oversampled limiter at ceiling −0.3 dB
   and re-measures (iterates until in spec).
2. The limiter should touch **only heroes**, ≤ 2–3 dB of gain reduction. If
   it works harder, the balance is wrong (texture too loud forces everything
   down, or the hero is 10 LU above T): lower the offending cues and re-render.
   `se.py mix` warns when it took > 3 dB. Typical cause: **sparse
   content** (a few hits, no bed) — integrated loudness only counts the
   sounding parts, so it is pushed hard. Fix: add an ambience/room-tone bed,
   or master quieter (`--target-lufs −16…−18`) for turn-down-only platforms
   (YouTube, TikTok); never crush the hero to hit a number.
3. Never normalise with a compressor/maximiser to "get louder". Loudness
   comes from balance; peaks are for the hero.

## 10. Measure and record

`se.py mix` reports `loudness` and `checks`; or run
`se.py loudness mix.wav --platform <id>`. Pass = integrated within tolerance
**and** true peak ≤ ceiling. Then set every rendered cue `status: leveled`
and state the numbers in your report: "−17.1 LUFS, −1.6 dBTP, LRA 6".
Always report LRA for pieces over 10 s and compare it with the platform guide.

## 11. Verify the export

The file that ships is the one to check, not the mix you rendered. Exports
have silently shipped different audio (stale render, muted track, wrong
version, picture-only export with old audio). For every delivered file:

`se.py loudness delivered.mp4 --reference mix.wav` → `verified: true` needs
waveform correlation ≥ 0.9, offset ≤ 10 ms, every 2 s window ≥ 0.8,
integrated within 0.5 LU, true peak ≤ mix + 0.5 dB, duration within 0.1 s.
`se.py mix --mux` runs this automatically (`export_check`). A failure is a
stop: re-export and check again before reporting done.

## Other targets in a host tool

In an editor/DAW, do the same order: bus/track groups, clip gain, ducking
(sidechain or keyframes), then a loudness-normalise step and a true-peak
limiter on the master, then measure an export (not the timeline meter alone).

## Sources

ITU-R BS.1770-5; EBU R 128 / Tech 3343 (production guidelines, LRA, anchor
practice); ATSC A/85 §5 (dialogue anchor); Netflix mix specs (dialog gating);
practitioner ranges from Sonnenschein, Viers, Holman; details research/mix.md.
