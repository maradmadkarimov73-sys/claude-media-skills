> Read when: a hero does not feel big, a piece feels flat or tiring, or you are deciding where to drop sound out.

# Silence and dynamics — size comes from contrast

The ear judges loudness against the last 0.5–3 s. A hit after a drop sounds
bigger than the same hit after a wall of sound, at the same peak level.
Design the *before* as carefully as the hit.

## 1. Kinds of silence

| Kind | What remains | Use |
|------|--------------|-----|
| Full drop | nothing (digital silence) | mograph, social, logos, comedic "record scratch" — only where no room exists |
| Room-tone drop | room tone / air at −50…−60 dBFS | film, drama, documentary — true zero sounds like a dropout |
| Selective drop | one element (a breath, a clock, a heartbeat, a tone) | tension, subjective moments, focus |
| Muffle | everything low-passed 300–800 Hz, −10…−20 dB | subjective shock, underwater, dream |
| Music-only drop | effects removed, music continues | montage, emotional beats |
| Effects-only drop | music cut, effects/ambience continue | tension, realism, "the world stops being a film" |

## 2. The pre-hit drop (the most useful dynamic move)

- Duration: **6–15 frames** (≈ 250–600 ms) before a hero hit. Shorter than
  ~4 f is not perceived as silence; longer than ~1.5 s becomes a pause the
  audience reads as story.
- Depth: drop the preceding material ≥ 15–20 dB (or to room tone).
- Shape: hard cut for trailers/action/comedy; 2–6 f fade for drama.
- Optional: an inhale, suck-back or reverse swell *into* the drop end,
  ≤ −10 dB below the hit.
- Then: the hit's transient lands on the frame (`sync.md`), with a tail ≥ 1 s
  so the space re-opens.

## 3. Where silence belongs (spot it as a `silence` moment)

- Before the single peak of a piece (always consider).
- At shock: an explosion, a death, a slap — drop after the impact, then let
  the world fade back over 1–3 s (subjective).
- At realisation: a character understands — remove ambience, keep one tone.
- After a punchline: 6–12 f of nothing gives the laugh room.
- At logo/end card: the sting, then ≥ 0.5 s of tail/silence before the end.

Not: silent gaps on autoplay social feeds in the first 1 s (reads as broken
audio), or in UI demos where sound marks feedback.

## 4. Dynamics across a piece

- **Arc**: map loudness to the emotional arc from the brief. The peak's
  short-term loudness should be 4–8 LU above the piece's quiet passages
  (cinema/trailer up to 10–15 LU; social/mobile 3–6 LU).
- **Never constant**: a 30 s piece needs at least one dip and one peak;
  a 2-minute piece needs breathing room every ~20–40 s.
- **Staircase**: successive heroes before the peak should not all be max;
  escalate (e.g. −6, −3, 0 dB relative), so the peak still grows.
- **Fatigue**: dense high-energy sound > ~20–30 s without relief tires
  listeners; insert a 1–2 s lower-density passage.
- **Loudness targets** are integrated over the whole piece: dynamics within
  the piece are free as long as the integrated value and true peak meet the
  target (`references/mix/`).

## 5. Density as dynamics

Dynamics is not only level. Thinning layers, narrowing the band, or going
mono → wide all create contrast at the same loudness:

- Before the peak: fewer layers, narrower band (cut sub and highs), mono-ish.
- At the peak: full band, wide, sub present.
- After: tail only, wide, decaying.

## 6. Diagnosing flatness

| Symptom | Fix |
|---------|-----|
| Hero hit feels small | add pre-hit drop; lengthen body 100–200 ms; add sub with harmonics; reduce competing elements 0.5 s before |
| Everything sounds equally loud | demote weight-3 cues −6…−10 dB or delete; heroes stay |
| Mix tiring | shorten tails of repeats; cut 3–5 kHz harshness on repeats; add a low-density passage |
| Silence feels like a bug | keep room tone; make the drop clearly *motivated* by picture (a cut, a look, a held frame) |

Sources: Murch, "Dense Clarity – Clear Density"; Bryan Jerden interview
(Designing Sound, 2012); Thom, *Designing a Movie for Sound*; Moore,
*Psychology of Hearing* (loudness adaptation, temporal integration). Detail
in `research/craft.md`.
