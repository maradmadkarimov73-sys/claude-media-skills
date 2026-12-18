> Read when: a vehicle runs, revs, shifts, passes, brakes or skids — cars, trucks, motorcycles, EVs, buses, trains, propeller aircraft, helicopters, boats — interior or exterior.

# Vehicles and engines

An engine is one rhythm: **firing rate**. Every exhaust note, idle lope
and redline scream is that rate through a pipe. Derive it from rpm, move
it with the picture, and the vehicle drives; a pitched loop only slides.

## 1. Physics

- **Firing rate.** 4-stroke: f = cylinders × rpm / 120. 2-stroke:
  cylinders × rpm / 60. Idle 4-cyl at 800 rpm → 27 Hz (a throb); 4-cyl at
  6500 → 217 Hz; V8 at 800 → 53 Hz, at 6000 → 400 Hz; single-cylinder
  4-stroke bike at 6000 → 50 Hz; V10 at 19 000 → 1.58 kHz (a scream).
  Harmonics of f carry the note; brightness rises with throttle.
- **Half orders.** Cylinders are never identical; imbalance adds content
  at multiples of rpm/120 (the engine cycle): the lope of an idle, the
  burble of a cross-plane V8 (uneven firing per bank), the rumble of a
  boxer with unequal headers. Flat-plane V8s and inline engines are
  smoother and higher.
- **Exhaust pipe.** Quarter-wave resonances in hot gas (c ≈ 500 m/s at
  ≈ 350 °C): f_n = (2n − 1) · 500 / (4 L). A 1.5 m pipe → 83, 250, 417 Hz.
  When the firing rate meets a pipe mode the note swells (cabin drone).
  The muffler removes most content above 300–500 Hz; straight pipes keep it.
- **Load.** Open throttle = larger pressure pulses: +6 to +12 dB, brighter.
  Off-throttle (overrun) drops level and brightness; unburnt fuel igniting
  in the exhaust pops and crackles (sparse, 2–10 per second).
- **Gears.** rpm(t) follows speed ÷ gear: an upshift drops rpm by the ratio
  step (typically ×0.55–0.8: 1st→2nd ≈ −40 %, 4th→5th ≈ −20 %) in
  0.1–0.5 s, then rises again more slowly in each higher gear. A rev that
  never drops is a stuck loop.
- **Tyres.** Above ≈ 40–50 km/h, tyre–road noise exceeds the powertrain on
  most cars. Tread-block impacts at v / tread pitch: 25 m/s over 3 cm
  pitch → 830 Hz; the tyre band sits 700–1300 Hz and rises with speed.
  Skid squeal: stick-slip near 1 kHz; gravel: grain crunch (`footsteps-cloth.md`).
- **Wind.** Aero noise ∝ v⁶ in intensity: dominant above ≈ 100–130 km/h
  (`whoosh.md`).
- **Pass-by.** Doppler (c + v)/(c − v): 50 km/h → 1.4 semitones,
  100 km/h → 2.8 st, 200 km/h → 5.7 st, 300 km/h → 8.6 st. Level ∝ 1/r.
- **Electric.** No firing rate: inverter whine (switching 2–16 kHz and
  its sidebands moving with speed) + motor slot whine + gear whine
  (`industrial.md`), tyres and wind. Pedestrian warning sounds (AVAS) are
  mandatory below 20 km/h (UN R138) or 30 km/h (US FMVSS 141).
- **Rotors and props.** Blade-pass = blades × rpm / 60. Helicopter main
  rotor 2–5 blades at 250–400 rpm → 10–30 Hz thump (blade slap when
  advancing tips approach Mach 1); tail rotor 5–10× faster, a buzz.
  Propeller aircraft 2–4 blades × 2000–2700 rpm → 70–180 Hz drone.
- **Rail.** Jointed track: clack pairs at v / rail length (18–25 m) with
  the bogie's axle spacing (≈ 2.5 m) as the "da-dum" gap. Welded track:
  no clacks, just rolling roar and flange squeal on curves (1–5 kHz).

## 2. Layers

| Layer | Content | Rule |
|-------|---------|------|
| exhaust | firing rate + harmonics through pipe and muffler | the note; follows rpm exactly |
| intake / engine bay | induction roar, valve-train tick, belts | rises with rpm and throttle; brighter, lower level |
| mechanical | gear whine (gearbox mesh, `industrial.md`), turbo whistle, blow-off hiss | gear whine = teeth × shaft rate |
| tyres | rolling band 700–1300 Hz, surface texture | ∝ speed; dominant above 40–50 km/h |
| wind | aero noise | ∝ v³ pressure; dominant at highway speed |
| body / interior | boom 30–80 Hz, rattles, cabin resonance | interior perspective only |
| events | shifts, pops, brakes, horn, doors | story sync points |

Interior vs exterior: interior is low-passed engine (cabin cuts > 500 Hz
by 20–30 dB), strong boom, road rumble, wind on the glass; exterior is
exhaust-led and brighter. Cut perspective with the camera, not halfway.

## 3. Catalogue

| Vehicle / moment | Numbers | Recipe | CatID |
|------------------|---------|--------|-------|
| car idle | 4-cyl 700–900 rpm → 23–30 Hz lope | `engine -p rpm=800 -p load=0.1 -p uneven=0.3` | `VEHCar` |
| muscle car rev | V8 900 → 5500 rpm in 0.6–1 s | `engine -p cylinders=8 -p rpm=900 -p rpm_end=5500 -p load=1` | `VEHCar`, `VEHRace` |
| acceleration run | rpm up per gear, drop by ratio step | one `engine` per gear, crossfade at shifts | `VEHCar` |
| motorcycle single | 1 cyl, 3000–9000 rpm → 25–75 Hz thump | `engine -p cylinders=1 -p pipe_m=1` | `VEHMoto` |
| sport bike inline-4 | 10 000–14 000 rpm → 330–470 Hz | `engine -p cylinders=4 -p rpm=12000` | `VEHMoto` |
| 2-stroke scooter / dirt bike | ×2 rate of a 4-stroke: buzzy | `engine -p strokes=2 -p cylinders=1` | `VEHMoto` |
| truck / bus diesel | 6 cyl 600–2000 rpm → 30–100 Hz, clatter | `engine -p cylinders=6 -p mech=0.6` + air brake `hiss` | `VEHTruck`, `VEHBus` |
| EV | whine 2–16 kHz rising with speed, tyres | `motor -p slots=36` + tyre bed | `VEHElec` |
| pass-by | Doppler + 1/r | `whoosh -p speed=28 -p distance=4` under an engine loop | `VEHBy` |
| skid | squeal ≈ 1 kHz, 0.3–2 s | library | `VEHSkid`, `VEHTire` |
| brakes | squeal 1–16 kHz; air brake hiss | `hiss -p duration=0.8` | `VEHBrake` |
| door, trunk | closure thunk (`mechanisms.md`) | `latch -p size=3 -p material=steel` | `VEHDoor` |
| helicopter | 10–30 Hz blade slap + turbine whine | library; slap rate = blades × rpm / 60 | `AEROHeli` |
| prop plane | 70–180 Hz drone | library | `AEROProp` |
| train | clack pairs at v / 25 m | library | `TRNClak`, `TRNDiesl`, `TRNElec` |
| boat outboard | 2-stroke/4-stroke + water slap | `engine` + `liquids.md` slosh | `BOATMotr` |

## 4. Making it

- Write rpm(t) from the picture: idle, the rev or gear changes, cruise.
  Then f(t) = cylinders × rpm(t) / 120 is the note's fundamental at every
  frame. `se.py synth engine` renders one segment (rpm → rpm_end,
  exponential); chain segments at each shift with a 20–50 ms crossfade.
- Recorded engines (onboard, exhaust, intake) are the hero for real cars:
  choose recordings near the target rpm (pitch-shifting more than ±3
  semitones changes the character), and use the synth to fill gaps or
  re-time a rev to the picture.
- Game engines: crossfade 4–8 constant-rpm loops by rpm, separate
  on-load and off-load sets; firing-rate math tells you which loop to
  pitch to which rpm.
- Pops on overrun sit just after the throttle lifts (0.1–0.5 s), sparse.

## 5. Don'ts

- One loop pitched up for an acceleration (formants and pipe modes move
  with it: chipmunk engine).
- Upshifts with no rpm drop, or rpm that ignores the speedometer on screen.
- Interior perspective with the full exterior exhaust brightness.
- Pass-bys without Doppler, or Doppler on a vehicle driving with the camera.
- An EV with an engine note (unless it is the designed AVAS).

## Sources
Firing order and engine orders: Heywood, *Internal Combustion Engine
Fundamentals* 1988 · exhaust acoustics: Munjal, *Acoustics of Ducts and
Mufflers* 2014 · tyre–road noise: Sandberg & Ejsmont, *Tyre/Road Noise
Reference Book* 2002 · AVAS: UNECE Regulation 138; US FMVSS No. 141 ·
rotor blade-pass and blade slap: Leishman, *Principles of Helicopter
Aerodynamics* 2006 · Doppler and 1/r: `whoosh.md`.
