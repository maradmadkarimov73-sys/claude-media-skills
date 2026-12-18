---
id: industrial-grit
name: Industrial and gritty machinery
family: film
---

> Read when: the brief is factories, workshops, heavy industry, dystopian or post-industrial worlds, machine-made music videos, "noisy, broken, loud" mechanical atmospheres.

## Feel
Massive, relentless, physical, slightly sick: machines that work too hard
for too long. Precision in the rhythms, damage in the textures. References:
industrial documentaries, dystopian sci-fi factories, industrial music.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 2–4 / 6–12 / continuous beds per 10 s |
| Realism         | hyperreal — real machine physics, exaggerated weight and wear |
| Sync tightness  | 0 to −1 frame on every visible stroke; beds locked to visible rates |
| Music relation  | sound design is the music, or music built from the machine rhythms |
| Silence         | rare; used as a weapon: a full stop after a breakdown or a hero hit |
| Loudness        | youtube (≈ −14 LUFS) / film −24…−27 LUFS dialnorm with 12–18 LU range |

## Palette
MACHInd, MACHMech, MECHGear, MECHHydr, MOTRElec, METLImpt, METLFric,
METLCrsh, CHAINMvmt, AIRHiss, TOOLPneu, ELECBuzz, ELECArc, AMBInd, DSGNRmbl.
Synth: `motor`, `press`, `conveyor`, `hiss`, `hum`. Families:
`families/industrial.md`, `families/impacts.md`, `families/mechanisms.md`.
Never: a generic factory loop whose rhythm ignores the picture, clean UI
tones, sweet music stingers, cartoon gags.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| impact (press, hammer, drop) | `hyperreal`: transient + iron body + sub + hall tail | `sweetened` production sound |
| mechanism (lock, clamp, valve) | `literal` full sentence (actuate → seat) | `hyperreal` with sub on the seat |
| move (conveyor, arm, crane) | `literal` drive whine following speed | `minimal` |
| place (new hall/area) | `prelap` the next hall's bed 0.5–1 s | hard cut for shock |
| beat (failure, breakdown) | `subjective`: spin-down, squeal, then silence | `silence` |
| rhythm (cut to machines) | `rhythmic`: strokes on the edit grid | — |

## Signature moves
1. **Derived rhythms**: every periodic sound uses rates from the picture
   (teeth × rpm/60, SPM, belt speed / roller pitch).
2. **Three depths**: near machine dry, mid machines panned and detuned, far
   hall as low wash with distant impacts.
3. **Wear layer**: one squeal, rattle or grind every 5–15 s.
4. **Saturated bed, clean heroes**: soft-clip and low-pass the bed at
   6–8 kHz; keep hero transients unclipped on top.
5. **Breakdown arc**: rpm sag → rattles grow → bang → spin-down → silence.

## Don'ts
- Constant full-scale noise (no contrast, no fear, ear fatigue).
- All machines at one rpm (phasing).
- Wrong mains hum for the country (50 Hz → 100 Hz hum; 60 Hz → 120 Hz).
- Reverb identical on near and far sources.

## Sources
`families/industrial.md` (rates, layers, wear) · ISO 10816 machinery
vibration practice · IEC 60038 mains frequencies.
