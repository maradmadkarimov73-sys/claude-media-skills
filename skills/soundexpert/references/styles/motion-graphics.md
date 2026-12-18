---
id: motion-graphics
name: Motion graphics
family: motion-graphics
---

> Read when: the brief matches flat or 3D animated shapes, type and icons — brand films, product explainers, title sequences, logo animations.

## Feel
Clean, tactile, confident: every element seems made of a material and snaps
into place on the beat. References: studio mograph reels, Apple-style
product films, broadcast idents.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 1 / 4–8 / 2–6 cues per 10 s (weight 1/2/3) |
| Realism         | stylised (abstract-to-hyperreal materials) |
| Sync tightness  | pops/impacts 0 to −1 f; whoosh peak on arrival or −1 f; risers top on settle |
| Music relation  | supports — music sets the grid; SFX pitched to its key |
| Silence         | 6–12 f drop before logo or reveal; otherwise continuous |
| Loudness        | youtube / social (≈ −14 LUFS, −1 dBTP); see mix/loudness-targets.md |

## Palette
First: real, specific sources — UIClick, MECHClik, keyboard keys,
PAPRHndl / GLASTonl / WOODImpt as "materials" for shapes, DSGNImpt (tight,
short) timed from the motion; MUSCPluck / MUSCChim (tuned) only when music
exists. Whooshes (SWSH, short) and risers only on a hero move that earns one.
Bed: none by default.
Never: a blip per keyframe/label, constant synth pads, cliché startup-intro
music, fake-hype risers, realistic gunshots, explosions, long cinematic booms, crowd walla,
cartoon boings (unless brief says playful).

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| appear | `musical` pop/pluck in key | `abstract` blip |
| disappear | `minimal` reverse pop or nothing | silence |
| move | silence (most moves) | `abstract` short swish on hero moves only |
| impact | `hyperreal` tight thud + tick | `musical` tuned hit |
| transform | `hyperreal` material click/settle on settle frame | `anticipation` (hero only) |
| text | silence (labels are not story beats) | `literal` key tick for typed text |
| ui | `musical` soft click | `literal` click |
| beat / logo | `silence` → soft hit or sting tied to the theme | `anticipation` + sting |
| cut | `rhythmic` on downbeat or nothing | whoosh across, peak −1 f |

## Signature moves
1. **Material assignment**: decide what each shape is "made of" (paper,
   glass, rubber, metal) and use that family for every interaction with it.
2. **Pitch ladder**: list/bullet pop-ins step up the scale (1-3-5-8 of the
   key), each 1–2 dB quieter than the last except the final.
3. **Small designed set**: 4–8 sounds for the whole piece, each placed at a
   measured frame; music in conformed cues that stop where the story holds
   its breath (05-build §8b).
4. **Logo sting**: 6–12 f pre-drop, sting transient on lock frame, tail 1.5–3 s,
   music resumes or ends under the tail.
5. **Key-match**: every tonal SFX within the music's key; shift ±1–3 st.

## Don'ts
- One sound per keyframe, label or moving element ("AI sloppy" clutter).
- A constant synth bed under everything.
- Long cinematic whooshes (> 1 s) on 10-frame moves.
- Untuned bells/chimes clashing with the music key.
- Same pop sample on every element with no pitch/variation.
- Sub-heavy hits that vanish on phones and eat headroom.

## Sources
Material Design sound; mograph studio practice; Chion (added value). See research/craft.md.
