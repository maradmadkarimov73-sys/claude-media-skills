> Read when: something moves fast past or across the frame — pass-by, swing, swipe, throw, flip, spin, camera whip, transition — and needs air: whoosh, swish, swoosh, by.

# Whoosh: moving air

A whoosh is the air an object disturbs, heard as it approaches, passes and
leaves. It is **not** the object. Three numbers decide it: **speed**,
**closest distance**, **object thickness**.

## 1. Physics

- **Level.** Turbulent noise is an aeroacoustic dipole: intensity ∝ v⁶,
  pressure ∝ v³. Doubling speed → +18 dB. Slow motion is near-silent air;
  fast is loud. A swing's level follows its speed curve, peaking where the
  tip is fastest (usually mid-arc, not at the end).
- **Brightness.** Turbulence centre rises with speed: arm 5–10 m/s dull
  (≤ 2 kHz), sword tip 25–40 m/s bright, projectile 100+ m/s hiss/crack.
- **Tone.** A thin edge sheds vortices at the Aeolian frequency
  f = St · v / d, St ≈ 0.2: sword blade 5 mm @ 30 m/s → 1.2 kHz whistle;
  staff 25 mm @ 15 m/s → 120 Hz; rope 8 mm @ 20 m/s → 500 Hz. Thin + fast =
  tonal; thick + slow = airy.
- **Pass-by.** Level ∝ 1/r, maximum at the closest point; pitch shifts by
  Doppler f′ = f · c / (c + v_r): approaching higher, receding lower. Total
  drop = (c + v)/(c − v): 30 m/s → 3.0 semitones, 80 m/s (race car) → 8 st.
- **Distance.** Far pass-bys are longer, quieter, and darker (air absorbs
  highs ≈ 1–3 dB per 100 m at 4–8 kHz); close ones are short, loud, bright.

## 2. Anatomy and sync

| Part | Pass-by | Swing |
|------|---------|-------|
| pre | rises from silence, darker (approaching) | wind-up: near silent |
| peak | closest point: loudest, centre-panned | fastest point of the arc |
| post | falls, darker and lower (Doppler), pans away | follow-through, decays faster than it rose |

- **Sync point = the peak.** Place the peak on the frame where the object
  crosses the camera's centre line, or where a swing is fastest. For a
  transition whoosh, peak on the cut frame (or 1–2 f before it).
- Asymmetry: real whooshes rise more slowly than they fall for receding
  objects; swings are roughly symmetric. A file whose peak is at the end is
  a riser, not a whoosh.
- Duration from picture: the time the object is visibly fast. Typical: UI
  swipe 120–250 ms, arm swing 200–400 ms, sword 150–350 ms, car-by 1.5–4 s,
  jet flyover 4–10 s, camera whip 150–300 ms.

## 3. Types and treatments

| Type | Picture | Design | Synth / CatID |
|------|---------|--------|---------------|
| swish | small, fast: arm, cane, whip, paper | short, bright, airy; tone ≤ 0.2 | `whoosh -p mode=swing -p speed=15` · `SWSH` |
| blade | sword, knife, axe | tonal (Aeolian whistle) + metal shing on draw | `whoosh -p mode=swing -p speed=30 -p diameter=0.005 -p tone=0.6` · `WEAPSwrd` |
| heavy | club, hammer, body, large prop | slower, darker, more low air; tone 0 | `whoosh -p mode=swing -p speed=10 -p diameter=0.08` · `WHSH` |
| pass-by | object flies past camera | Doppler, 1/r, stereo travel | `whoosh -p mode=pass -p speed=40 -p distance=1.5` · `WHSH` |
| projectile | arrow, thrown knife, bullet-by | very short, tonal for arrows (fletching flutter), crack for supersonic | `whoosh -p speed=60 -p diameter=0.008 -p tone=0.5 -p duration=0.35` · `WEAPArro`, `BLLTBy` |
| spin | propeller, rotor, twirling staff | repeated whooshes at rotation × blades rate | render one swing, repeat at rate with ±5 % jitter |
| cloth / flag | cape, sheet, flag | flaps: low-mid bursts, irregular | `CLOTHFlp` |
| designed / transition | cuts, wipes, logo moves, text slides | stylised: tonal sweeps, reverse swells, granular; often pitched to music | `DSGNWhsh`, `TOONSwsh` |
| camera whip | whip pan | broadband, short, peak mid-pan | `whoosh -p mode=swing -p speed=20 -p duration=0.25` |

Stylised (mograph, UI, transitions): whooshes are decorations, not physics —
but the same rules (peak on the frame, level follows speed, brighter =
faster) still make them feel right.

## 4. Layering a hero whoosh

1. Air (broadband) — the body.
2. Tone (whistle or pitched sweep) — character, 6–10 dB under.
3. Sub swell (40–80 Hz, ≤ 200 ms around the peak) — only for big/heavy.
4. Material sweetener at the end (sword shing, cloth snap) — the arrival.
5. Pan: follow screen direction; wide stereo only for pass-bys.

## 5. Density and fatigue

- Mograph/editing: ≤ 1 whoosh per 2 s; never one per keyframe.
- Alternate files and pitch (±2 st) on every repeat; whooshes are the most
  recognisable repeats in all of sound design.
- A whoosh into an impact: end the whoosh 0–30 ms before the impact frame
  (the air stops when the object stops), or let the impact cut it.
- In dialogue scenes, high-pass whooshes at 200 Hz and keep them ≥ 8 dB
  under speech.

## 6. Don'ts

- Peak not on the frame (the #1 whoosh error).
- Slow object, loud whoosh (level must follow speed).
- Doppler on objects that do not pass the camera (a swipe across a phone).
- Same whoosh on every transition.
- Whoosh on a fade or dissolve (no motion, no air).

## Sources
Curle 1955 / Lighthill 1952 (aeroacoustic dipole v⁶) · Strouhal 1878
(Aeolian tones, St ≈ 0.2 for cylinders over a wide Re range) · Doppler 1842 ·
ISO 9613-1 (air absorption) · Farnell, *Designing Sound* (swords, fly-bys).
