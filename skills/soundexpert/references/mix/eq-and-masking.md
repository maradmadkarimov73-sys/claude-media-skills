> Read when: two sounds fight (dialogue buried, hits smeared, mix muddy or harsh), or choosing/pre-processing files so they do not.

# EQ and masking

Masking: a louder sound hides a quieter one **in the same critical band**
(and slightly above it — upward spread of masking is strong, so lows mask
mids more than mids mask lows). Fix in this order: **choose a different
sound → move it in time → level → EQ**. EQ is the fourth option, not the
first.

## Who owns which band

| Band | Character | Owner by default | Everyone else |
|------|-----------|------------------|---------------|
| < 40 Hz | rumble, sub | nobody (high-pass everything) except one designed sub hit | HPF 30–40 Hz |
| 40–100 Hz | weight, kick, sub drop | the hero body, or the music bass — never both at once | HPF 80–120 Hz on foley, UI, dx, amb |
| 100–300 Hz | boom, warmth, **mud** | body of impacts; dx chest | cut 2–4 dB on beds when crowded |
| 300–800 Hz | box, honk | rarely anyone | gentle cuts clean layering |
| 1–4 kHz | **intelligibility**, attack, presence | dialogue; transients | dip 2–4 dB in music/amb under dx |
| 4–8 kHz | sibilance, crack, clarity | transients, UI | de-ess dx at 5–8 kHz |
| 8–16 kHz | air, sparkle | sweeteners, ambience detail | LPF distant elements (air absorption) |

Phone speakers: ≈ 200 Hz – 8 kHz usable. Anything that must survive a phone
needs energy in 200 Hz – 5 kHz.

## Moves that change decisions

- **High-pass almost everything.** Foley 80–120 Hz, UI 150–300 Hz, dx
  80–100 Hz, ambience 60–100 Hz. Rumble you cannot hear still eats
  headroom and trips the limiter.
- **One sub at a time.** Two sources below 80 Hz → phase cancellation,
  wasted true-peak headroom. Choose by weight (hero wins).
- **Carve the bed, not the anchor.** Dialogue present: music −2…−4 dB
  bell at 2–3 kHz, Q ≈ 1 (or a dynamic EQ keyed from dx).
- **Cut narrow, boost wide.** Cuts Q 2–6; boosts Q 0.7–1.5, ≤ 3 dB.
- **Distance = less top.** −3…−6 dB shelf above 6–8 kHz and less level
  pushes a sound back.
- **Harshness after layering**: stacked transients sum at 2–5 kHz; cut one
  layer there instead of the bus.
- **Mud after layering**: tails + beds pile up at 150–400 Hz; shorten tails
  (fade_out_ms) before EQ.

## Time beats frequency

Two sounds in the same band can coexist if they do not overlap in time:
offset the whoosh tail to end 1–2 frames before the impact, start the
ambience swell after the line. In a cue sheet this is `fade_out_ms`,
`trim.out_s` and `anchor.offset_ms` — cheaper than EQ and works in every
adapter.

## In plain ffmpeg

The cue sheet has no per-cue EQ field. To EQ a file before placing it:

```
ffmpeg -i in.wav -af "highpass=f=100,equalizer=f=2500:t=q:w=1:g=-3,lowpass=f=12000" out.wav
```

Write the processed file into `cue.file`, keep the original path in
`cue.note`. Bus-level EQ: render stems (`--stems`), process, re-sum
(adapters/ffmpeg.md §stems).

## Quick diagnosis by ear or meter

- Fold to mono and listen — masking gets worse; if dx survives mono on a
  phone proxy, it survives everywhere.
- Solo the anchor, then unmute others one by one; the one that makes the
  anchor less intelligible is the masker.

## Sources

Zwicker & Fastl, *Psychoacoustics* (critical bands, upward spread of
masking); ISO 226:2023; ANSI S3.5 (speech intelligibility index band
importance: 1–4 kHz); practitioner EQ ranges — research/mix.md.
