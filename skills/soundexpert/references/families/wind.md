> Read when: the scene needs wind — breeze, gusts, storm, desert, mountain, coast, rooftop, interior wind through gaps, foliage, flags — as an ambience or a moment.

# Wind

Wind has no sound of its own. You hear it **meeting things**: obstacles
(whistles), surfaces and plants (rustle), the ear/mic (buffeting), openings
(howl). Design the things, then drive them all with one speed curve.

## 1. The speed curve drives everything

- Speed u(t) = mean × (1 + gust(t)). Gusts are a mean-reverting random
  process (Ornstein–Uhlenbeck), time constant 1–5 s; gust strength 0.2
  (steady breeze) to 0.6 (squally). Gust peaks last 2–8 s; lulls between.
- Everything follows u: level of the bed ∝ u², whistle pitch ∝ u,
  rustle density ∝ u. One curve, many layers → believable. Independent
  random layers → a fan, not weather.
- Beaufort for numbers: breeze 3–5 m/s (leaves rustle), fresh 8–10 (small
  trees sway, wires start to sing), strong 11–14 (whistling wires, hard to
  use an umbrella), gale 17–24, storm 25+.

## 2. Layers

| Layer | Physics | Sound | Level rule |
|-------|---------|-------|------------|
| bed | broadband turbulence | pink/brown noise low-passed at 150 + 45·u Hz (exterior) | ∝ u² |
| whistle | Aeolian tones of wires, edges, railings: f = 0.2 · u / d | narrow tones gliding with u: 4 mm wire @ 8 m/s → 400 Hz; 2 mm @ 12 m/s → 1.2 kHz | only above ~60 % of mean speed, ∝ u³ |
| howl | Helmholtz cavities, gaps, chimneys, doors ajar | resonant 100–600 Hz moans, slow pitch movement | interior only, stronger on gusts |
| foliage | leaves, grass: many tiny contacts | high noise grains 2–8 kHz, density ∝ u; trees: low creaks 0.5–2 Hz | ∝ u^1.5, flutter fast (0.05–0.1 s) |
| debris / props | flags, cloth, tarps, signs, cans | flaps (`CLOTHFlp`), rattles, clanks — sparse, triggered by gust peaks | on gust peaks only |
| buffet | air hitting the mic/ear | low thumps < 150 Hz | avoid unless POV/handheld documentary |

Interior wind (heard through walls/windows): bed low-passed hard (≤ 300–
500 Hz), whistle and howl strong (gaps), occasional window rattle on gusts,
no foliage. This is the classic "storm outside, cosy inside".

## 3. Scenes

| Scene | Mean u | Gust | Layers |
|-------|--------|------|--------|
| calm meadow | 3–4 | 0.25 | bed (very low), foliage gentle, birds from `AMBForst` |
| coast / cliff | 8–12 | 0.4 | bed, foliage (grass), sea under it, occasional whistle |
| desert | 6–10 | 0.5 | bed + sand hiss (fine high noise ∝ u³), no foliage, no whistle |
| mountain / summit | 12–20 | 0.5 | strong bed, buffet, whistle off rocks (low, 100–300 Hz), no foliage |
| city rooftop | 6–10 | 0.45 | bed, whistle (antennas, railings), distant traffic |
| snowstorm | 12–18 | 0.6 | bed bright, snow hiss, muffled world (low-pass everything else) |
| interior storm | 15–25 outside | 0.6 | interior profile: dark bed, howl, rattles, roof creaks |
| sci-fi alien world | any | any | add tonal howls in a scale, bending pitch with u |

## 4. Making it

- `se.py synth wind -p speed=10 -p gust=0.45 -p whistle=0.4 -p leaves=0.3
  -p duration=30 --loop` → a seamless bed with the physics above.
  `-p interior=1` for wind heard from inside. Duration ≥ 20 s for beds under
  dialogue (shorter loops become audible after 2–3 repeats).
- Recorded wind (`WIND`, `WINDGust`, `WINDInt`, `WINDTonl`, `WINDVege`): pick
  by dominant layer; layer two at most and keep their gusts from fighting
  (offset by ≥ 5 s, or automate one).
- Story moments: a gust is a `beat` — automate a +6 to +10 dB swell over
  1–2 s on the moment (door opens, character looks up, reveal), with the
  whistle rising in pitch. A sudden drop to silence is stronger still.
- Under dialogue: bed −22 to −28 LUFS short-term, high-pass at 80–120 Hz,
  dip 300 Hz–3 kHz by 3 dB when speech runs; let gusts happen between lines.

## 5. Don'ts

- Constant-level noise labelled "wind" (no gusts = air conditioner).
- Whistle pitch fixed while the gusts change.
- Foliage in a desert, whistles in an open field with nothing to whistle.
- A 10 s loop under a 2-minute scene.
- Wind louder than the actors can believably talk over.

## Sources
Strouhal 1878 (Aeolian tones, f = St·u/d, St ≈ 0.2) · Beaufort scale (WMO)
· Ornstein–Uhlenbeck turbulence models for gust time series (engineering
wind-load practice) · Farnell, *Designing Sound*, "Wind" (procedural layers).
