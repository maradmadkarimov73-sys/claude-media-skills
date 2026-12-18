> Read when: setting `gain_db` on cues or buses, or a mix sounds unbalanced even though it measures on target.

# Leveling — numbers for balance

The procedure lives in `method/06-level.md`. This file is the depth: how to
turn a measurement into a `gain_db`, and what to do when balance fails.

## Meter vocabulary (pick the right one)

| Quantity | Window | Use it for |
|----------|--------|-----------|
| Momentary (M) | 400 ms | single events: impacts, UI, stings — `max_momentary_lufs` |
| Short-term (S) | 3 s | beds, music, dialogue phrases — `max_short_term_lufs` |
| Integrated (I) | whole file, gated | delivery spec only |
| LRA | distribution of S (10th–95th pct) | how dynamic the piece is |
| True peak | 4× oversampled | the ceiling; never a loudness proxy |
| Sample peak | raw samples | ignore for decisions |

1 LU = 1 dB of gain. A +3 dB `gain_db` moves M, S and I by +3 LU.

## From measurement to gain

```
gain_db = role_level − measured_level
role_level = T + offset   (offsets: method/06-level.md §4)
```

Example, YouTube (T = −14): a generated impact measures
`max_momentary_lufs −6.2`; hero impacts sit at T+4 = −10 → `gain_db −3.8`.
A rain loop measures integrated −19; ambience bed T−16 = −30 →
`gain_db −11`.

Rounding: 0.5 dB steps; nobody hears 0.1.

## Layered sounds (one `group`)

Set the group by its loudest layer, then layers relative to it:
transient −3…−8 dB under the body (it cuts through anyway), tail −6…−12,
sweetener −8…−15. Sum check: the group's M should land on its role level;
the layers add ≈ +1…+3 LU over the body alone.

## Repeats

Same sound n times close together: drop each repeat 1–2 dB relative to the
first unless it is the punchline (rule of three: 3rd is biggest). Vary
±2 dB randomly otherwise.

## Distance and size

- Inverse square: −6 dB per doubling of distance; use −3…−6 dB plus a
  high-cut (air absorption) for "farther".
- Off-screen sounds sit 3–6 dB under on-screen equivalents unless they are
  the story.
- Bigger is not louder: bigger = more low body + longer tail at the same M.

## Equal-loudness consequence

At low playback levels (phones, laptops) lows and extreme highs drop out
(ISO 226:2023). A mix balanced loud on monitors sounds thin and texture-free
on a phone. Balance at a realistic level (≈ 70–75 dB SPL for online content,
79–82 for TV, 85 cinema) or check with the phone proxy in 07-review.

## When balance fails — symptom → fix

| Symptom | Cause | Fix |
|---------|-------|-----|
| Limiter takes > 3 dB | hero 8+ LU above T, or many simultaneous peaks | lower the hero 2–3 dB, shorten overlapping tails |
| Mix on target but feels quiet | wide LRA: long quiet stretches, a few loud hits | raise beds/texture 2–4 dB or compress the music bus lightly |
| Dialogue hard to follow on phone | music/amb in 1–4 kHz; music not ducked | duck deeper (−12), EQ dip in music (`eq-and-masking.md`) |
| Everything sounds equally important | offsets too close | spread: texture −10, support 0, hero +5 |
| Hero disappears | preceded by loud content | carve 300–500 ms of space before it (−6 dB or silence) |
| Integrated drifts after limiting | limiter working hard | se.py re-gains automatically; fix the balance anyway |

## Game assets (no linear mix)

Level each asset to its category reference instead of a timeline:
dialogue ≈ −23 LUFS integrated per line (console), UI −24…−30 momentary,
weapons/hero −14…−18 momentary, ambience loops −30…−35; then the in-game
mix bus snapshots apply ducking. Then measure 30 min of play against
`game-console` / `game-mobile`.

## Sources

ITU-R BS.1770-5; EBU Tech 3341 (M/S/I definitions), Tech 3342 (LRA);
ISO 226:2023; IASIG/GANG IESD reference levels; practitioner ranges —
research/mix.md.
