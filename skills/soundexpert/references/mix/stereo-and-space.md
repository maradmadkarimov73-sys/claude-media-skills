> Read when: setting `pan`, choosing mono vs stereo files, adding reverb/space, or delivering beyond stereo.

# Stereo and space

## Pan (`cue.pan`, −1 left … +1 right)

`se.py mix` uses a constant-power balance law normalised to unity at
centre: at ±0.5 the near side gains ≈ +2.3 dB and the far side ≈ −5.3 dB;
at ±1 the far side is silent.

| Element | Pan |
|---------|-----|
| Dialogue / VO | 0, always (centre; phones and mono fold-down) |
| Hero impacts | 0 … ±0.2 — heroes live in the centre |
| On-screen sources | follow the picture: x position ∕ (frame width ∕ 2) − 1, scaled × 0.6 (full pan sounds detached on TV) |
| Pass-bys / whooshes | move with the object if the tool can automate pan; else place at the side it exits ±0.4 |
| UI sounds in video | follow the element on screen, ±0.3 max |
| Ambience / music | stereo files, pan 0 (they are already wide) |

Never pan anything important hard to one side: a phone speaker or one
earbud loses it.

## Mono vs stereo files

- **Mono** for point sources: impacts, foley, UI, VO. Pan places them.
  `se.py mix` copies mono to both channels at unity.
- **Stereo** for beds: ambience, music, wide design. Check mono
  compatibility: fold to mono; if the level drops > 3 LU or an element
  vanishes, the file has phase problems (wide chorus, spaced mics, M/S
  tricks) — choose another or use one channel.
- Stereo transient layers smear sync; use mono transients.

## Space (reverb, distance)

- Match space to the picture: interior → short room (0.3–0.8 s), hall →
  1.5–2.5 s, exterior → little reverb but early reflections or slap if
  near walls; cartoons/UI → dry.
- Put reverb on the **tail** layer or a send, not on transients (smears
  sync).
- One shared space per scene (same reverb on everything in that place)
  glues; a different reverb per sound sounds like a sample pack.
- Distance = lower level + less high end + more reverb ratio. Close-up =
  dry, full-range, slight low-end boost (proximity).
- Pre-delay 10–30 ms keeps clarity on dialogue and hits.
- In plain ffmpeg: bake reverb into the file before placing
  (`aecho=0.8:0.6:40|70:0.3|0.2` as a crude room; better a convolution
  `afir` with an IR) and keep the dry original path in `cue.note`.

## Width and the phone

Most short-form views are mono phone speakers or one earbud. Width is a
bonus for headphones, never information. Important content: centre.
Check: `ffmpeg -i mix.wav -ac 1 mono.wav` then `se.py loudness mono.wav`
(≤ 3 LU drop).

## Beyond stereo

- 5.1 / 7.1 (film, TV, streaming): dialogue in C, music/amb in L/R +
  surrounds, LFE only for designed sub (never needed for content to work).
  Netflix 2.0 downmix lowers C by 3 dB — check the stereo fold-down.
- Atmos/object audio: out of scope for `se.py`; deliver stems (`delivery.md`)
  and let the mixer place objects.
- Games: point sources are mono and positioned by the engine; ambiences are
  stereo/quad beds; the engine applies distance curves.

## Sources

Constant-power pan law (Griesinger; DAW −3 dB law); ITU-R BS.775
(multichannel layout); Netflix mix specs (downmix); research/mix.md.
