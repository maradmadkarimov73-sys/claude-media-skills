---
id: game-arcade
name: Arcade / casual game
family: games
---

> Read when: the brief matches casual, mobile, puzzle, platformer, retro or hyper-casual games and their trailers — rewards, combos, clear feedback.

## Feel
Instant, rewarding, readable: every action confirms; rewards feel good
because they rise in pitch and sit in the music's key. References:
Nintendo feedback design (coins, jumps, power-ups), match-3 and mobile
casual games, chiptune.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 1–2 / 6–12 / 2–6 cues per 10 s |
| Realism         | stylised (tonal, chiptune or toy-like) |
| Sync tightness  | 0 to −10 ms (feels instant); combos on grid |
| Music relation  | supports; SFX in the music key; reward jingles replace music briefly |
| Silence         | short music duck on big rewards (−6…−10 dB, 0.5–1.5 s) |
| Loudness        | game-console / mobile game target; trailers youtube |

## Palette
GAMEArcd, GAMEVideo, BEEPLofi, MUSCChim, MUSCPluck, MUSCSynth (square/
triangle), MUSCToy, TOONPop, TOONBoing, UIClick, SCIRetro, coin/collect
tones, MUSCStngr (level up).
Never: realistic violence, long reverbs, dissonant rewards.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| ui (collect) | `musical` 2-note rising, in key | `abstract` blip |
| ui (combo) | `musical` pitch +1 scale step per combo | `rhythmic` |
| impact (enemy hit) | `cartoon` punchy pop | `hyperreal` (if action) |
| beat (level up / win) | `musical` jingle 1–3 s, music ducked | — |
| beat (fail) | `musical` descending / minor 2–3 notes | `cartoon` deflate |
| move (jump) | `musical` rising blip | `cartoon` boing |
| appear (power-up) | `musical` sparkle | `anticipation` |

## Signature moves
1. **Combo ladder**: each successive hit/collect within 1 s steps up the
   scale (cap at the octave, then repeat); a break resets to the root.
2. **Rewards in key**: intervals of major 3rd, 5th, octave for gains;
   falling minor 3rd or tritone-free descent for losses.
3. **Voice limits**: cap the same sound at 3–4 simultaneous instances.
4. **Juice**: a hit = 30–80 ms transient + 100–200 ms tonal body; screen
   shake frames get a low thump.
5. **Rare = bigger**: sound size scales with reward rarity.

## Don'ts
- Rewards out of key with the music.
- Identical repeats at high frequency (coin spam fatigue) — round-robin
  3–5 files or pitch by scale degree.
- Fail sounds harsher than reward sounds (punishes play).

## Sources
Nintendo/Kondo practice; Overwatch "Pavlovian response"; game-audio variation practice. See research/craft.md.
