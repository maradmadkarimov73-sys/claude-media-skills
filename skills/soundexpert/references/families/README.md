> Read when: a cue belongs to a family of sounds with its own physics (mechanisms, guns handled, machines, tools, impacts, whooshes, wind, UI, desktop gestures, liquids, fire, electricity, vehicles, footsteps and cloth, creatures and voices) — pick the one family file, read it, design from its numbers.

# Sound families

A **style** says how a whole piece sounds (density, realism, loudness). A
**family** says how one *kind* of sound works: what makes it, in what order,
at what frequencies and times. Styles pick the dials; families supply the
physics. Write the family id into `cue.family`.

| id | file | Covers |
|----|------|--------|
| `mechanisms` | `mechanisms.md` | latches, locks, switches, detents, hinges, springs, lids, buckles: the grammar of a part that *works* |
| `firearms-handling` | `firearms-handling.md` | reloads, slide/bolt racks, pumps, revolvers, magazines, casings; shot anatomy for context |
| `industrial` | `industrial.md` | factories, presses, conveyors, motors, gearboxes, pneumatics, hum; gritty, noisy, broken |
| `tools-satisfying` | `tools-satisfying.md` | hand and power tools, ratchets, tape measures, zips, oddly-satisfying macro content |
| `impacts` | `impacts.md` | hits, drops, bounces, debris; material and size from frequency and decay |
| `whoosh` | `whoosh.md` | pass-bys, swings, swishes, transitions; aeroacoustics and Doppler |
| `wind` | `wind.md` | breeze to gale, gusts, whistles, interiors, foliage; loops |
| `ui-interaction` | `ui-interaction.md` | clicks, buttons, toggles, sliders, keys, scroll, notifications |
| `desktop-gestures` | `desktop-gestures.md` | drag and drop, resize, window open/close/minimise, snap, cursor, zoom |
| `liquids` | `liquids.md` | drips, pours, bubbles, fizz, boiling, splashes, sloshing, waves, underwater, mud |
| `fire` | `fire.md` | candles to wildfires, ignition, crackle, torches, fireballs, sizzle, extinguishing |
| `electricity` | `electricity.md` | hum, arcs, sparks, welding, Tesla coils, thunder, neon, power up/down, sci-fi energy |
| `vehicles` | `vehicles.md` | engines from rpm, gears, exhaust, tyres, pass-bys, EVs, trucks, bikes, rotors, trains |
| `footsteps-cloth` | `footsteps-cloth.md` | gait and cadence, shoe × surface, cloth passes by fabric, leather, gear jingle |
| `creatures-vocals` | `creatures-vocals.md` | efforts, breaths, screams, animals, monsters, cute creatures, insects, wings: size from formants |

Not yet written (use `impacts.md` + the nearest style until they exist):
destruction at scale, magic.

## The physics kernel (every family uses it)

Most sounds are an **exciter** driving a **resonator**. Name both before
you search or generate; the brief's numbers become the sound's numbers.

**Exciters**
- *Contact*: a force pulse lasting the Hertz contact time τ. Spectrum is
  flat up to ≈ 1/τ, then falls: steel on steel τ ≈ 0.05–0.1 ms (bright to
  10 kHz+), wood 0.5 ms (≈ 2 kHz), rubber 3 ms (≈ 300 Hz). Faster hits are
  slightly shorter, τ ∝ v^−1/5: harder = brighter, not only louder. The
  softer partner sets τ.
- *Friction*: sliding noise; bandwidth and level rise with speed. Machining
  marks, teeth and threads add bumps at `speed / spacing` Hz.
- *Turbulence*: air noise; level ∝ v³ (dipole, intensity ∝ v⁶), centre rises
  with speed; a thin body sheds an Aeolian tone at f = 0.2·v/d.
- *Rotation*: periodic events at shaft rate × count (teeth, blades, slots).

**Resonators (modal bodies)**
- Each mode decays as e^(−π f η t) → **T60 = 2.2 / (f·η)**. Higher modes die
  faster at constant loss factor η; that is why a strike starts bright and
  ends dull.
- Loss factor η (as held or mounted): steel 0.002 · brass 0.0008 · glass
  0.0015 · aluminium 0.003 · cast iron 0.004 · wood 0.012 · plastic 0.03 ·
  concrete 0.05 · rubber 0.15. A hand on the part multiplies η by 2–8.
- Mode ratios come from shape: bar (pin, rod, slide, key) 1 : 2.76 : 5.40 :
  8.93; ring/bell/glass 1 : 2.83 : 5.42 : 8.77; plate (1 : 1.37) 1 : 2.04 : 2.96 : 3.78;
  membrane 1 : 1.59 : 2.14 : 2.30; string/air column 1 : 2 : 3.
- **Size**: the same shape scaled by k rings at f/k. Half the size → one
  octave up. Use this to sell scale before any processing.
- **Material is decay, not pitch.** A plastic and a steel part of the same
  pitch differ by ~15× in ring time. To make a part "more metal", lower η;
  to make it "cheaper", raise it.

**Sequences**
- Bounces: v₁ = √(2gh); each bounce v_k+1 = e·v_k; gap t_k = 2v_k/g. A drop
  from 1 m with e = 0.5: gaps 0.45, 0.23, 0.11, 0.06 s — the ear knows this
  accelerating rhythm; random gaps read as fake.
- Rotations: mesh/clack/blade-pass f = count × rpm / 60. Change rpm and
  every component moves together; a fixed loop pitched up does not.
- Pass-bys: Doppler f′ = f·c / (c + v_r), c = 343 m/s. At 30 m/s the pitch
  drops 3.0 semitones through the pass; level follows 1/r.
- Firing and gait: engine firing f = cylinders × rpm / 120 (4-stroke);
  footsteps every 60 / cadence s with 2–3 % spread. Rhythm from the body
  or the crank, never from the edit.

**Sources with their own pitch**
- Bubbles: Minnaert f = 3.26 / r (r in m): 3 mm → 1.1 kHz.
- Tubes and tracts: closed–open tube F_n = (2n − 1) c / (4L): a filling
  glass, an exhaust pipe (c ≈ 500 m/s hot), a vocal tract (17.5 cm →
  490, 1470, 2450 Hz). Longer = lower = bigger.
- Flames puff at 1.5 / √D Hz; AC arcs and hum sit at 2 × mains.

## Why mechanisms satisfy (design to this)

1. **Closure.** The last contact confirms the state change (locked, seated,
   on). It is the loudest, lowest and shortest-tailed event in the gesture:
   loud = it happened, low = it is solid, damped = nothing is loose.
2. **Predictability.** Machined repeats are regular: timing spread ≤ 2–3 %,
   level ±1 dB. Regularity reads as precision; ±10 % reads as hand-made.
3. **Tight sync.** 0 to −1 frame on the contact. A late click breaks
   causality instantly (craft/sync.md).
4. **Rich transient, dry body.** Detail at 2–6 kHz carries "tactile"; tails
   under 150 ms keep it close. Reverb kills satisfaction.
5. **Anticipation then release.** Friction or travel builds (rising level and
   brightness), the seat releases it. Silence of 50–200 ms before the final
   click doubles its weight.
6. **Correct physics.** Pitch, decay and rhythm consistent with the object's
   size and material — the audience cannot name the error, but feels it.

## Making the sounds

- Recorded or library audio is the hero when the audience knows the object
  from life (a real gun, a real door). Search with the CatIDs in each family.
- `scripts/se.py synth <recipe>` renders the physics above (mechanisms,
  machines, air, UI, bubbles and pours, fire, arcs, engines, footsteps,
  cloth, source-filter voices) with exact sync points and named marks for every
  contact: `se.py synth --list`. Use it as the hero for stylised picture,
  UI, motion graphics and abstract machines; as a layer (transient,
  sweetener, sub) under recordings for realistic picture.
- `--variations N` renders round-robin variants (seed and ±4 % parameters);
  `--loop` folds the tail into the head for seamless machine and wind beds.
- The JSON per file gives `sync_point_s`, `marks` and a ready
  `generate{}` block: copy it into `cue.query.generate` so the cue is
  regenerable. Licence: `source: "procedural"`, `terms: "generated"`.

## Sources
Rossing, *The Science of Sound* (modes, loss factors) · Rayleigh, *The Theory
of Sound* (ring and bar modes) · Johnson, *Contact Mechanics* (Hertz contact
time) · van den Doel et al., "FoleyAutomatic", SIGGRAPH 2001 (modal contact
synthesis) · Cook, *Real Sound Synthesis for Interactive Applications* 2002 ·
Farnell, *Designing Sound* 2010 (procedural machines, wind, motors) · Curle
1955 (aeroacoustic dipoles). Longer notes: `research/families.md`.
