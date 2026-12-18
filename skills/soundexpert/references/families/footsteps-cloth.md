> Read when: someone walks, runs, climbs, lands, shifts weight, or moves in clothes — footsteps on any surface, shoes, bare feet, cloth passes, jackets, leather, armour and gear jingle.

# Footsteps and cloth

A footstep is a **heel then a forefoot** on a **surface** at a **cadence**.
Cloth is friction whose density follows **limb speed**. Both are timed by
the body's gait, so derive them from it and they move like a person.

## 1. Gait numbers

| Pace | Cadence (steps/min) | Step interval | Heel → forefoot | Force (× body weight) |
|------|---------------------|---------------|-----------------|------------------------|
| stroll | 80–95 | 0.63–0.75 s | 80–120 ms | 1.0–1.1 |
| walk | 100–120 | 0.50–0.60 s | 60–100 ms | 1.1–1.3 |
| brisk | 125–135 | 0.44–0.48 s | 50–70 ms | 1.2–1.4 |
| jog | 150–170 | 0.35–0.40 s | 0–30 ms (midfoot) | 2–2.5 |
| sprint | 180–210 | 0.29–0.33 s | forefoot only | 2.5–3 |

- **Variability.** Healthy stride intervals vary 2–3 % (coefficient of
  variation). Exactly regular steps read as a machine; ±10 % read as
  limping, drunk or stumbling — use that on purpose only.
- **Level.** Running hits 2–3× the force of walking: +6 to +9 dB, shorter,
  a single contact. Heavy characters: lower body, more floor boom.
- **Heel then forefoot.** Walking heel strike is the louder, sharper
  contact; the forefoot lands 60–100 ms later at ≈ −6 dB and duller,
  then toe-off may scuff. Running lands on one contact.
- **Turns, stops, weight shifts.** A stop is two quick steps (the second
  softer) then silence; a turn adds a pivot scuff 80–200 ms; standing
  weight shifts are tiny creaks of the shoe and floor.

## 2. Shoe × surface

The shoe sets the **contact time** (brightness); the surface sets the
**body** (ring or crunch).

| Shoe | Contact | Sound |
|------|---------|-------|
| hard sole (leather, dress) | ≈ 0.4 ms → bright to 2–3 kHz | click + sole body |
| heel (stiletto, block) | ≈ 0.15 ms, tiny area → 3–8 kHz | sharp tick, the brightest step |
| sneaker / rubber | ≈ 2–3 ms → ≤ 400 Hz | soft thud; squeak on polished floors (stick-slip 1–4 kHz) |
| boot (heavy) | hard heel + mass | low thump + click, buckles/laces jingle |
| bare foot | ≈ 4 ms skin | soft slap, wet slap on tile |

| Surface | Physics | Sound | CatID |
|---------|---------|-------|-------|
| concrete, stone | stiff, damped | dry knock 150–800 Hz, short | `FEETHmn` |
| wood floor | plate on joists | boom 50–120 Hz + knock, creaks on old boards | `FEETHmn`, `WOODFric` |
| tile, marble | stiff, lightly damped | bright, ringing 1–4 kHz, echoey rooms | `FEETHmn` |
| metal grate, stairs | steel plate | ring + rattle 300 Hz–3 kHz | `FEETHmn`, `METLImpt` |
| gravel | many stones shifting | grain cloud 1–6 kHz, 60–120 ms per contact | `FEETHmn`, `ROCKMvmt` |
| snow | crystals breaking | crunch 500 Hz–2 kHz, 100–200 ms; squeaks below ≈ −10 °C | `SNOWMvmt` |
| sand | grains, damped | muted shush, no click | `DIRTMvmt` |
| grass, leaves | blades, dry leaves | soft swish / crackle 2–8 kHz | `VEGEGras`, `VEGELeaf` |
| mud, puddle | suction, splash | squelch + suction on lift (`liquids.md`) | `LIQSuct`, `WATRSplsh` |
| carpet | absorbent | almost silent; cloth and creaks carry it | `FOLYFeet` |

## 3. Cloth

- **Physics.** Fabric rubbing fabric: many micro-slips, a grain cloud whose
  density and level follow limb speed (peak mid-swing, silent at rest).
  Arms swing once per stride on each side: cloth rustle repeats at the
  **step rate**, peaking between footfalls, not on them.
- **Fabric band.** Weave and fibre stiffness set the band:

| Fabric | Band | Character | CatID |
|--------|------|-----------|-------|
| silk, lining | 5–8 kHz | fine, quiet hiss | `CLOTHMvmt` |
| nylon, technical jacket | 3–7 kHz | loud bright swish | `CLOTHMvmt` |
| cotton | 1.5–4 kHz | soft rustle | `FOLYClth` |
| denim | 1–3 kHz | scratchy, seams catch | `FOLYClth` |
| wool, fleece | 0.6–2 kHz | soft, low, near silent | `FOLYClth` |
| leather | 300 Hz–2 kHz | creak: stick-slip pulses 20–130 per second, rising with speed | `LETHRCreak` |
| cape, flag, sheet | low flap | snaps on direction changes; wind-driven (`wind.md`) | `CLOTHFlp` |

- **Gear.** Keys, buckles, holsters, armour plates jingle at the step rate,
  hit on the footfall ± 20 ms: small modal bodies (`impacts.md`).

## 4. Layers

| Layer | Content | Sync | Level |
|-------|---------|------|-------|
| heel | contact + surface body | heel touches (frame) | 0 dB |
| forefoot | softer contact | +60–100 ms (walk) | −6 dB |
| surface texture | crunch, scuff, creak | on and after contacts | −6 to −12 dB |
| cloth | rustle per limb swing | between footfalls | −12 to −20 dB |
| gear | jingles, straps | footfall ± 20 ms | −10 to −18 dB |
| body | weight boom on floors | with heel | heavy characters only |

## 5. Making it

- `se.py synth steps -p count=8 -p cadence=110 -p surface=wood -p
  shoe=hard` (sync = first heel; marks give every heel and forefoot).
  Running: `-p cadence=170 -p heel_toe_ms=10 -p weight=2`.
  Stilettos on tile: `-p shoe=heel -p surface=tile`. Snow: `-p surface=snow
  -p shoe=soft`.
- Cloth: `se.py synth cloth -p fabric=nylon -p duration=0.5` per arm swing,
  sync = peak (mid-movement). Leather creak: `-p fabric=leather`.
- Realistic picture: perform or pick recorded steps per character (same
  shoes all scene); spot heels frame by frame, then nudge to 0 to −1 frame.
  Use the synth for stylised, motion-graphics and abstract characters, and
  for timing guides.
- Story: only the steps that matter at full level; crowds and backgrounds
  as walla-like beds. Off-screen steps need rhythm, not sync.

## 6. Don'ts

- One footstep sample repeated (the ear hears the copy by step 3); use
  ≥ 4–6 variants per surface, ±1–2 dB, ±2–3 % timing.
- Steps that change surface without the picture changing it.
- Sneakers that click, dress shoes that thud.
- Cloth on the footfall instead of the swing; cloth louder than the steps.
- Perfectly regular gait for a human (unless robotic or military drill).

## Sources
Cadence: Tudor-Locke et al. 2019, Br. J. Sports Med. ("walking cadence and
intensity"); Heiderscheit et al. 2011, Med. Sci. Sports Exerc. (running
step rate) · gait phases: Perry & Burnfield, *Gait Analysis* 2010 · stride
variability: Hausdorff et al. 1995, J. Appl. Physiol. · ground reaction
force: Cavanagh & Lafortune 1980, J. Biomech. · granular synthesis of
crunch: Cook 1997, "Physically informed sonic modeling (PhISM)", Computer
Music J. · walking sound perception (gender, shoe, surface): Li, Logan &
Pastore 1991, JASA · friction/creak: Akay 2002,
"Acoustics of friction", JASA.
