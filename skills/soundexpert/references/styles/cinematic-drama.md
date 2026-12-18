---
id: cinematic-drama
name: Cinematic drama
family: film
---

> Read when: the brief matches live-action narrative film or series, short films, dramatic scenes where sound must be believed, not noticed.

## Feel
Invisible and true: the audience feels the room, the weather, the
character's state, never "sound design". References: Coen/Lievsay
minimalism, Fincher/Klyce control, Thom's point-of-view design.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 0–1 / 1–3 / 2–6 cues per 10 s (most texture is ambience + foley) |
| Realism         | literal, sweetened at heroes |
| Sync tightness  | foley 0 to −1 f; lip-sync ±1 f; ambience changes at cut or prelap |
| Music relation  | supports, sparse; effects can carry tension alone |
| Silence         | room-tone drops at realisation and shock; never digital zero |
| Loudness        | broadcast-ebu (−23 LUFS) / streaming spec; dialogue-anchored |

## Palette
AMBRoom, AMBUrbn, AMBRurl, AMBForst (per place), FOLYFeet, FOLYClth,
FOLYProp, FOLYHand, DOOR*, VEH*, WIND*, RAIN*, CRWDWalla (distant),
subtle DSGNTonl / DSGNDron for tension under scenes.
Never: whooshes on cuts, braaams, cartoon, UI, obvious library stock
(the Wilhelm scream, stock thunder).

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| place | `prelap` ambience 0.5–2 s | hard cut with the picture |
| cut | none (ambience carries) | `prelap` |
| impact | `sweetened` literal (+ low body ≤ 3 dB) | `subjective` |
| move | `literal` foley | silence |
| beat (realisation) | `silence` / selective drop | `subjective` tone |
| appear (character enters) | `offscreen` footsteps before entry | literal |
| speech | protected: everything ducks | — |
| silence | room-tone drop | selective (clock, breath) |

## Signature moves
1. **Ambience as score**: one bed per place; change its density/level to
   track tension (−3…−6 dB as scene tightens), remove it at the turn.
2. **Point of audition**: the mix follows who the scene is about; over-the-
   shoulder shots favour what that character hears.
3. **Off-screen world**: 1–2 distant events per minute (dog, car, door)
   make the world exist beyond frame; keep them below dialogue by ≥ 15 dB.
4. **Single small hero**: in tense scenes, one tiny sound (a cap, a click,
   a drip) at full detail becomes the hero.
5. **Shock fade-back**: after violence, muffle (LPF 500 Hz) and return
   over 1–3 s.

## Don'ts
- Hard-cut ambiences at every picture edit within one scene.
- Foley louder than dialogue or with mismatched room.
- Sweeteners the viewer can name ("that's a whoosh").
- Music doubling every emotion the actor already plays.

## Sources
Thom 1999; Murch 2005; Lievsay on No Country for Old Men; Chion (point of audition). See research/craft.md.
