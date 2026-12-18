---
id: music-video
name: Music video / music-led edit
family: social
---

> Read when: the brief matches a music video, lyric video, beat-synced montage or any edit where a finished song is the soundtrack and SFX must serve it.

## Feel
The song is the star; sound design is seasoning that lives inside its
rhythm and key, mostly in intros, breaks and transitions. References:
music videos with narrative intros, lyric videos, dance edits.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 0–1 / 0–3 / 0–2 cues per 10 s while the song plays; more in intros/outros |
| Realism         | per video; stylised in-song |
| Sync tightness  | on the song's grid (beat/subdivision); picture follows |
| Music relation  | leads absolutely; SFX never mask vocals |
| Silence         | only where the song breaks |
| Loudness        | the master song sets it; do not re-limit the master; youtube target |

## Palette
DSGNRise / DSGNWhsh in key (transitions into choruses), reverse cymbals,
vinyl stops/tape stops, DSGNImpt (on drops), AMB* for narrative intros,
TOONPop or MUSCPerc for lyric pops (if the song is playful).
Never: anything in the vocal band (1–4 kHz) during vocals; SFX off-grid.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| rhythm | `rhythmic` on beat, in key | none |
| cut (into chorus) | `anticipation` reverse swell ending on downbeat | — |
| beat (drop) | `hyperreal` impact layered under the drop | none |
| text (lyrics) | none or `musical` soft pop off-vocal | — |
| place (narrative intro) | `literal` ambience + dialogue | — |
| silence (song break) | tape stop / full drop | — |

## Signature moves
1. **Grid first**: compute `beat_s = 60 / BPM`; every SFX on a beat or 1/8.
2. **Key first**: risers and tonal hits in the song's key.
3. **Intro/outro stories**: narrative scenes before the song get full
   cinematic sound; crossfade into the song's first downbeat.
4. **Drop reinforcement**: one hit/sub under the first chorus drop only.

## Don'ts
- Competing with vocals.
- Re-mastering or limiting the delivered song.
- SFX on every cut (the song already accents them).

## Sources
Murch (encoded vs embodied); music-edit practice. See research/craft.md.
