> Read when: deciding whether to compress or limit anything, or the measured LRA / true peak is out of range.

# Dynamics — compression, limiting, LRA

Default stance: **balance first, process last, process little.** Sound
design for picture lives on contrast; a hero only feels big against
something smaller. Every dB of compression spends contrast.

## What to reach for, by problem

| Problem (measured) | Tool | Settings that work |
|--------------------|------|--------------------|
| True peak over ceiling after gain | true-peak limiter on master (`se.py mix` does it) | ceiling −0.3 dB under spec, 4× oversampled, attack ~1 ms, release 50–100 ms, ≤ 3 dB GR |
| LRA too wide for platform (social > 8 LU) | raise quiet beds/texture first; then gentle bus compression on music/amb | 2:1, attack 30 ms, release 300 ms, 2–4 dB GR |
| Dialogue level swings > 6 dB | clip gain per phrase first; then a dx compressor | 3:1, attack 5–10 ms, release 100–200 ms, 3–6 dB GR |
| Impact feels small | not compression: layer a body/sub, shorten the pre-hit sound, dip before | — |
| Impact too spiky (limiter hits it hard) | transient-safe gain: −2 dB on the transient layer | or a fast clipper on that layer only (≤ 1 dB) |
| Music bed fights everything | lower it; duck it | compression makes it denser, i.e. worse |

## LRA targets (guide, not spec)

| Context | LRA |
|---------|-----|
| Social / phone / in-feed | 4–8 LU |
| Web, YouTube long-form, podcasts | 6–12 LU |
| Broadcast TV | ≤ 15–20 LU (EBU Tech 3343) |
| Streaming drama, cinema, console games | 15–25 LU is normal; protect it |

LRA needs > 10 s of audio to mean anything; ignore it for stings.

## Limiter discipline

- Limit only at the end, only to catch peaks. Gain reduction > 3 dB means
  the balance is wrong (see leveling.md symptoms).
- Never "maximise" toward a louder number than the platform target: the
  platform turns it back down and you keep only the damage.
- True-peak, not sample-peak limiting, for any lossy delivery.
- `se.py mix` applies the limiter only if gain would push the true peak over
  the ceiling, and reports `limited: true` and the pre-master numbers so you
  can see how hard it worked.

## Contrast — the real dynamics tool

- Dip before the hero: 300–700 ms of −6 dB or near-silence before a weight-1
  hit makes it feel 3–6 dB louder (forward masking recovery +
  expectation). See craft/silence-and-dynamics.md.
- Thin before thick: remove low end in the bar before a drop/impact; let
  the impact bring it back.
- Keep one loud moment per scene: two heroes at T+6 sound like a ceiling,
  not a peak.

## Sources

EBU Tech 3342 (LRA), Tech 3343 (production guide), ITU-R BS.1770-5 (true
peak); Katz, *Mastering Audio* (limiter practice); research/mix.md.
