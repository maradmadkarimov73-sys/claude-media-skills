> Read when: water or any liquid is on screen — drips, drops, pours, glasses filling, bubbles, fizz, boiling, splashes, sloshing, streams, waves, underwater, mud and slime.

# Liquids: bubbles, columns, sloshing

Liquid sound is mostly **bubbles**, not the liquid. A splash you hear as
"water" is dozens of air pockets ringing at their own pitch. Size the
bubbles from the picture and the liquid reads right.

## 1. Physics

- **Bubble pitch (Minnaert).** An air bubble in water rings at
  f = 3.26 / r (r in metres): r 0.5 mm → 6.5 kHz, 1 mm → 3.3 kHz,
  3 mm → 1.1 kHz, 6 mm → 540 Hz, 15 mm → 220 Hz. Small = high, short;
  large = low, long. Pressure raises it: f ∝ √p, so at 10 m depth
  (2 atm) the same bubble is ×1.41 (+6 semitones).
- **Bubble decay.** d = 0.13 f + 0.0072 f^1.5 per second; ring time to
  −60 dB ≈ 6.9 / d. 1 kHz bubble → 19 ms; 300 Hz → 87 ms; 3 kHz → 5 ms.
  Ring longer than this and it reads as a synth, not water.
- **Bubble chirp.** A bubble rising to the surface rises in pitch:
  f(t) = f0 (1 + ξ d t), ξ ≈ 0.1. The "plink" of a drip is this chirp.
- **Drop entrainment.** A falling drop makes a bubble only in a narrow
  window of size and speed; outside it you get a dull tap and splash,
  no pitch. Both are real: plink for character, tap for realism variety.
- **Drop timing.** Fall time t = √(2h/g): 0.5 m → 0.32 s. Contact first,
  bubble 2–8 ms later (the crater pinches off), splash droplets fall back
  50–300 ms later as smaller, higher plinks.
- **Air column (filling).** The air above the liquid is a tube closed at
  the surface: f = c / (4 L_air), plus ≈ 0.6 × neck radius of end
  correction. A 25 cm glass from 10 % to 85 % full sweeps 380 Hz → 2.3 kHz.
  Listeners judge "almost full" from this rise; get its end pitch right.
- **Sloshing.** First mode of a container of length L, depth h:
  f = (1/2π) √((πg/L) · tanh(πh/L)). Bucket 0.3 m, half full → 1.5 Hz;
  bathtub 1.5 m → 0.5 Hz; tanker truck 10 m → ≈ 0.2 Hz. Slosh rhythm
  follows this, not the edit.
- **Viscosity.** Honey, mud, slime, paint: bubbles burst instead of
  ringing; low, slow pops 50–300 Hz plus suction; no clean pitch.
- **Fizz.** Carbonation bubbles are 0.1–0.5 mm (Minnaert above hearing):
  what you hear is surface bursts, a dense 2–10 kHz crackle, hundreds per
  second at the pour, decaying over 10–60 s.
- **Boiling.** A kettle is loudest *before* the boil: vapour bubbles
  collapse in cooler water (roar, 0.5–3 kHz). At full boil bubbles reach
  the surface intact and it quietens to a bubbling burble.

## 2. Layers

| Layer | Physics | Sound | Level |
|-------|---------|-------|-------|
| contact | drop or object meets surface | short noise click, 2–8 kHz, 1–4 ms | sync frame, −6 dB under bubble for drips |
| bubbles | Minnaert ringing | tonal blips, pitch by radius, chirp up | the hero of drips, pours, splashes |
| column / vessel | air column above the liquid | resonant band rising with fill | pours, bottles, glasses |
| stream | jet turbulence, droplets | hiss 1–6 kHz, density ∝ flow | taps, fountains, pours |
| body | large-scale motion | slosh 0.2–2 Hz, low wash 60–300 Hz | buckets, tubs, waves |
| return | droplets falling back | small plinks 50–300 ms after | splashes only |
| space | room or open air | tile bathroom bright; outdoors dry | room carries location |

## 3. Catalogue

| Event | Recipe | Numbers | CatID |
|-------|--------|---------|-------|
| tap drip into sink/pool | contact + one bubble | r 2–4 mm (0.8–1.6 kHz), 1–3 drips/s, ±10 % timing | `WATRDrip` |
| cave drip, echo | sparse drips, varied r | 0.1–0.5 drips/s, r 1–6 mm, long reverb is allowed here | `WATRDrip` |
| glass filling | stream + column + bubbles | column c/(4 L_air) rising; ends 1.5–3 kHz for a glass | `WATRPour`, `FOODPour` |
| bottle emptying (glug) | big bubbles through the neck | r 5–10 mm (330–650 Hz), a few per second | `LIQBubl`, `FOODDrnk` |
| soda / champagne | pour + fizz | fizz 2–10 kHz, dense, decaying over seconds | `WATRFizz` |
| boiling pot / kettle | collapse roar → burble | roar before boil, burble at boil, lid rattle 5–15 Hz | `WATRBubl`, `FOODCook` |
| hand in water, wading | splash + bubbles + slosh | many r 2–10 mm bubbles per stroke | `WATRMvmt`, `WATRSplsh` |
| object dropped in | contact, cavity collapse, bubble burst | big object: low bloop 100–300 Hz, 30–80 ms later | `WATRImpt` |
| stream / brook | bubble cloud | thousands/s, r 1–10 mm log-spread | `WATRFlow` |
| waves on shore | wash in, break, retreat | period 6–12 s swell; break = bubble burst, retreat = fizz | `WATRSurf`, `WATRWave` |
| lake lapping | small waves on hull/rocks | 0.5–2 Hz slaps | `WATRLap` |
| underwater | everything dark, bubbles close | airborne sound low-passed ≤ 500 Hz–1 kHz; bubbles full band | `WATRUndwtr`, `AMBUndwtr` |
| mud, slime | burst + suction | pops 50–300 Hz, no ring | `LIQSuct`, `LIQMvmt` |
| plumbing | flow in pipes, gurgles | drain gurgle = large bubbles 100–400 Hz | `WATRPlmb`, `WATRDran` |
| rain on water | drops entraining bubbles | drop r 0.5–2 mm: many plinks 6–20 kHz + hiss | `RAINWatr` |

Raindrop speeds (terminal): 1 mm diameter ≈ 4 m/s, 2 mm ≈ 6.5 m/s,
4 mm ≈ 8.8 m/s. Heavier rain = bigger drops = lower, louder hits.

## 4. Making it

- Drip: `se.py synth drip -p radius_mm=3` (sync = contact). Series:
  `-p count=8 -p rate_hz=1.5 -p jitter=0.2`. Hyperreal ASMR drip:
  `-p radius_mm=4 -p rise=0.15 -p splash=0.15`.
- Pour: `se.py synth pour -p vessel_cm=12 -p fill0=0.05 -p fill1=0.9
  -p duration=2.5` for a glass; `-p vessel_cm=30` for a bottle (lower
  start). Read the fill fractions off the picture at the start and end.
- Recordings first for splashes, waves and streams; layer one synth drip
  or bubble as a sweetener for close-ups that must sync to a frame.
- Size sells scale: a giant's drink uses bubbles 2–3× larger (an octave
  lower) and slower slosh; a miniature's uses smaller and faster.

## 5. Don'ts

- Bubbles that ring 200 ms at 1 kHz (synth tell; physics says ~20 ms).
- A pour whose pitch stays flat or falls while the glass fills.
- Slosh on the edit rhythm instead of the container's own period.
- Clean tonal bubbles in mud or honey.
- A splash without the return droplets 50–300 ms after.
- Airborne sounds at full brightness in an underwater shot.

## Sources
Minnaert 1933, "On musical air-bubbles and the sounds of running water" ·
Leighton, *The Acoustic Bubble* 1994 · van den Doel, "Physically-based
models for liquid sounds", ACM TAP 2005 (damping, chirp) · Pumphrey &
Elmore 1990, J. Fluid Mech. (drop entrainment) · Cabe & Pittenger 2000,
J. Exp. Psych. HPP (hearing vessel filling) · Gunn & Kinzer 1949 (raindrop
terminal velocity) · Ibrahim, *Liquid Sloshing Dynamics* 2005 · Aljishi &
Tatarkiewicz 1991, Am. J. Phys. (kettle noise) · Liger-Belair,
*Uncorked* 2004 (fizz). Longer notes: `research/families.md`.
