---
id: lofi-minimal
name: Lo-fi minimal
family: motion-graphics
---

> Read when: the brief matches calm, cosy, minimalist or aesthetic content — lo-fi loops, study streams, art-film shorts, slow brand moods, meditation.

## Feel
Warm, sparse, analogue: few sounds, soft edges, tape and vinyl texture,
room to breathe. References: lo-fi hip-hop visuals, slow-living vlogs,
minimalist brand films.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 0–1 / 0–2 / 1–3 cues per 10 s |
| Realism         | literal-soft or stylised-warm |
| Sync tightness  | relaxed: 0 to −2 f; textures free |
| Music relation  | leads (the lo-fi track); SFX blend into it |
| Silence         | long, natural; ambience carries |
| Loudness        | youtube (≈ −14 LUFS) but soft; low crest factor; LRA small |

## Palette
AMBRoom, RAIN* (window rain), AMBInsc / BIRDSong (soft), vinyl crackle,
tape hiss, FOLYProp (cup, page, pen), PAPRHndl, MUSCKeyd (soft keys), BEEPLofi,
WATRDrip, distant TRN*.
Never: hard hits, whooshes, risers, bright UI beeps, sub drops.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| appear | `minimal` soft foley | silence |
| move | silence | soft cloth/paper |
| impact | `minimal` soft, LPF 6–8 kHz | silence |
| place | `prelap` ambience crossfade 1–3 s | — |
| beat | `silence` or a single soft key | — |
| text | silence | soft tap |

## Signature moves
1. **Low-pass everything**: SFX LPF 6–10 kHz to sit with lo-fi music.
2. **Texture glue**: one continuous crackle/hiss bed at −40…−35 dBFS.
3. **Bit and wobble**: light saturation, 0.1–0.5 % wow/flutter on tonal SFX.
4. **One sound per scene**: let one domestic detail (kettle, rain, page)
   represent the place.

## Don'ts
- Bright, sharp transients.
- Density spikes; anything that startles.
- Polished "commercial" whooshes.

## Sources
Genre practice; silence-and-dynamics.md. See research/craft.md.
