> Read when: factories, workshops, production lines, presses, conveyors, motors, gearboxes, pumps, compressors, pneumatics, hum — clean "machine working" or gritty, noisy, broken, dystopian industrial.

# Industrial: machines working

A machine is a few periodic processes locked to one shaft. Find the shaft
speed, derive every rhythm from it, and the machine sounds real — change
speed and everything moves together. Wrong-rate loops are the #1 tell of
fake machinery.

## 1. Derive the rhythms

| Component | Frequency | Example |
|-----------|-----------|---------|
| shaft | rpm / 60 | 1500 rpm → 25 Hz (felt as a throb or wobble) |
| gear mesh | teeth × rpm / 60 | 40 teeth @ 1500 rpm → 1000 Hz whine, sidebands ± 25 Hz |
| fan / impeller blade-pass | blades × rpm / 60 | 7 blades @ 1200 rpm → 140 Hz hum + harmonics |
| electric motor (slot whine) | slots × rpm / 60 | 24 slots @ 3000 rpm → 1200 Hz |
| AC magnetostriction hum | 2 × mains | 100 Hz (50 Hz grid: Europe, Asia, Africa, AU) · 120 Hz (60 Hz: Americas, parts of JP/KR) |
| piston / compressor | cylinders × rpm / 120 (4-stroke) | 4 cyl @ 900 rpm → 30 pulses/s |
| press / stamping | strokes per minute (SPM) | 20–60 SPM mechanical; 3–15 hydraulic |
| conveyor clack | belt speed / roller spacing | 0.6 m/s / 0.12 m → 5 Hz |
| bottling / packing line | items per minute / 60 | 600 bpm line → 10 contacts/s |

Pick the mains frequency for the country on screen; a 120 Hz hum in a
German factory is wrong to anyone who knows.

## 2. Machine anatomy (layers)

| Layer | What | Level |
|-------|------|-------|
| drive | motor/whine/hum, steady | −12 to −18 dB under the hero |
| process | the periodic work: press hits, clacks, cutter, stamp, fill | hero, on picture |
| air | pneumatics: valve click + hiss (blow-down 0.2–1 s), exhausts | −6 to −12 dB |
| structure | the frame and floor answering hits: low ring 40–200 Hz | sweetener on the hero only |
| wear | squeal, rattle, loose panel, bearing grind | sparse, irregular, 1 per 5–15 s |
| space | the hall: big, hard, 1.5–4 s RT60 in a factory | tails only; dry close-up for macro |

Spatial layering of a factory bed: near (one machine you see, 0–3 m),
mid (2–4 neighbours, detuned speeds, panned), far (the hall: low wash,
distant impacts, PA, forklifts beeping 1 kHz at 1–2 Hz).

## 3. Process catalogue

| Process | Sentence per cycle | Synth / CatID |
|---------|--------------------|---------------|
| stamping press | hydraulic whine rises · die closes · **impact** (sub + iron frame + sheet ring) · release hiss · ram returns | `press -p spm=30` · `MACHInd` |
| hydraulic press (slow) | pump drone, pressure groan rising, crush/crack, pressure release hiss | `motor` + `hiss`, library crush |
| conveyor | roller clacks · belt rumble · drive hum · items thunk | `conveyor` · `MACHInd`, `AMBInd` |
| CNC / mill / lathe | spindle whine + tooth-pass (flutes × rpm / 60: 4 × 12 000 → 800 Hz) · chip spray · coolant hiss | `motor -p rpm=12000 -p slots=4` · `TOOLPowr` |
| robot arm | servo whine glides with joint speed · stop clunk · pneumatic gripper hiss-click | `motor` with spin_up/down = move times · `MOTRSrvo`, `ROBTMvmt` |
| pneumatic actuator | valve click · air in (short hiss) · **cylinder end-stop clack** · exhaust | `hiss` + `latch -p material=aluminium` |
| compressor | piston thump train + intake rasp + tank fill rising | `MACHPump`, `AIRHiss` |
| welding (arc) | crackle (random clicks 50–400/s) + 100/120 Hz buzz | `hum -p buzz=0.6` + crackle · `ELECArc` |
| grinder | motor whine + sparks: broadband hiss shaped by pressure | `TOOLPowr`, `METLFric` |
| forge hammer | massive impact, long hall tail, 30–60 blows/min | `press -p size=2.5 -p spm=45` |
| steam | valves, pressure release, condensate drips | `WATRStm`, `AIRHiss` |
| packing / bottling | glass ticks at line rate, cap twists, labeler whirr | `ratchet` at items/s · `GLASHndl` |

## 4. Gritty, noisy, broken ("fucked up") industrial

The aesthetic: machines past their service life, hostile spaces, too loud
for humans. It is still physics — just badly maintained physics.

- **Wear**: bearings → broadband grind with a rate wobble (shaft ± 5 %);
  loose part → a rattle at 1× or 2× shaft rate; worn gear → mesh with
  strong sidebands (`-p rattle=0.7`) and missing-tooth hits once per rev.
- **Instability**: drift the rpm ± 3–8 % slowly (every 2–6 s); one machine
  "hunting" (speed oscillating) reads as failing.
- **Squeal**: stick-slip metal squeal 1–4 kHz, irregular, short (0.2–1 s);
  1 per 10–20 s. Pair with a visible strain moment if possible.
- **Saturation**: drive the bed into soft clipping/distortion (tanh), then
  low-pass at 6–8 kHz: heard through cheap speakers, hearing damage,
  old film. Keep the hero transients clean on top.
- **Polyrhythm**: 3–5 cycles at unrelated rates (e.g. 0.67, 1.1, 2.3 Hz)
  that never line up. Industrial music builds grooves this way; for picture,
  let one rhythm match the cut pace.
- **Metal on metal**: chains, sheets thrown, girders — big modal bodies
  (iron, size 3–8) with long tails in a big hall.
- **Electrical sickness**: hum with buzz (`hum -p buzz=0.5`), arcing
  crackles, a fluorescent tube flicker (100/120 Hz buzz switching on/off).
- **Breakdown**: rpm sags, mesh pitch falls, rattles grow, a final bang,
  then spin-down (`motor -p spin_down=2.5`) and the hiss of everything
  relaxing. Silence afterwards is the payoff.

Levels: noisy ≠ loud mix. Integrate the bed −20 to −24 LUFS short-term under
dialogue; push hero impacts to −10 to −14 LUFS momentary. Contrast makes it
violent; constant loudness makes it fatiguing and flat.

## 5. Build checklist

1. Count shafts, blades, teeth, strokes on picture (frame-step one cycle;
   cycle time = frames / fps). Derive rates (table §1).
2. Drive layer first: `se.py synth motor -p rpm=… -p teeth=… --loop`.
3. Process hits on the picture frames; vary each hit ±1 dB, ±2 % pitch.
4. Air and wear layers sparse; structure ring on heroes only.
5. Space last: send all to one hall reverb (pre-delay 20–40 ms); keep
   macro shots dry.
6. Check: does every visible periodic motion have the right rate? Mute the
   drive layer — if the scene still works, the drive is too loud.

## 6. Don'ts

- A generic "factory ambience" loop whose rhythms ignore the picture.
- All machines at the same rpm (phasing, fake).
- Reverb on the near machine as wet as on the far one.
- Constant full-scale noise: no contrast, no fear.
- 120 Hz hum in a 50 Hz country (and vice versa).

## Sources
Gear-mesh, blade-pass and slot frequencies: standard machinery vibration
analysis (e.g. ISO 10816 practice, rotating-machinery diagnostics texts) ·
mains frequencies: IEC 60038 · Farnell, *Designing Sound* (motors, fans,
machines) · Rossing (modal metal) · industrial music polyrhythm: genre practice.
