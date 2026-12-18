---
id: game-adaptive
name: Adaptive game audio
family: games
---

> Read when: the brief is sound for an interactive game (not a video of one) — events, states, loops and parameters implemented in an engine or middleware.

## Feel
The player can play by ear: sounds encode state, threat and position;
the mix changes with game state; nothing repeats identically. References:
Overwatch (play by sound, importance system), Limbo/Inside (ambience as
score), state-based game mixing (Bridgett).

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | event-driven; cap concurrent voices per event (3–6) and globally (24–64) |
| Realism         | per game: literal to stylised — but always *readable* |
| Sync tightness  | engine latency ≤ ~50 ms input-to-sound; animation-event triggered (contact frame) |
| Music relation  | adaptive: layers/stems by state (explore, tension, combat) |
| Silence         | state transitions: duck ambience/music 3–10 dB for key events |
| Loudness        | game-console / mobile game target (integrated over 30 min of play) |

## Palette
Per game. Always: FEET* per surface (5+ variations each), FOLYClth (movement
layers), AMB* loops with one-shot randomised spots, UI* for menus,
weapon/ability families (transient/body/tail split for runtime layering),
VOX* barks.
Never: one-file events for frequent actions; baked reverb on 3D sources
(let the engine place them).

## Moment → treatment (cue sheet → events)
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| impact | `hyperreal` layered event, random container | `literal` |
| move (footstep) | `literal`, surface switch, random + pitch ±1 st | — |
| ui | `musical` consistent family | `minimal` |
| beat (objective) | `musical` stinger + music state change | `silence` |
| place | ambience state change, 1–3 s crossfade | reverb zone change |
| rhythm | music-synced events on beat/bar callbacks | — |

## Signature moves
1. **Information first**: rank sounds by gameplay relevance (threat > ally >
   ambience); duck lower ranks; enemy sounds louder/brighter than ally ones.
2. **Values to pitch**: map a parameter (health, charge, speed) to pitch or
   filter (e.g. 0→1 maps to +0→+7 st) so state is heard.
3. **Layered events**: transient, body, tail as separate randomised
   containers: 5 × 5 × 5 = 125 combinations from 15 files.
4. **No-repeat randomisation**: avoid last 1–2 played; pitch ±1–2 st,
   gain ±1–2 dB.
5. **Snapshots**: 3–5 mix states with defined bus ducks and transition times.

## Don'ts
- Designing linear "videos" of gameplay instead of reusable events.
- Unlimited voices (phasing, clipping in big fights).
- Music and effects both peaking on every kill (fatigue in 10 minutes).

## Engine/middleware
Cue sheets translate to events, containers and parameters in
`references/adapters/fmod.md`, `adapters/wwise.md`, `adapters/unity.md`,
`adapters/unreal.md`, `adapters/godot.md`.

## Sources
Lawlor & Neumann GDC 2016; Bridgett, *Game Audio Mixing*; A Sound Effect on game audio variation. See research/craft.md.
