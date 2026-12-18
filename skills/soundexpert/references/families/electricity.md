> Read when: electricity or energy is heard — hum, buzz, arcs, sparks, short circuits, welding, Tesla coils, lightning and thunder, neon and fluorescent lights, power up/down, stun devices, sci-fi energy, force fields, zaps.

# Electricity and energy

Electricity makes no sound until it moves something: iron (hum), air
(arcs, sparks, thunder), or a speaker (the designed layer). Name which,
and the rates follow from the mains, the gap and the distance.

## 1. Physics

- **Hum.** Transformer and ballast cores change length twice per mains
  cycle (magnetostriction): fundamental **2 × mains** = 100 Hz (50 Hz
  grids) or 120 Hz (60 Hz grids), with harmonics. Loose laminations add a
  rattling buzz on the same fundamental. Pick the grid for the country on
  screen (`industrial.md`).
- **AC arc.** Arc conductance follows the current magnitude and the arc
  re-ignites at every current zero. Radiated pressure ∝ d(power)/dt, so
  the arc buzzes at 2 × mains with a sharp re-ignition click each half
  cycle: harsh, rich in harmonics to 8 kHz+. This is the "zzzt" of a
  welding arc, a shorting cable, a Jacob's ladder.
- **DC arc / short-circuit welding.** No mains rhythm: broadband crackle
  ("frying"), with short circuits 20–200 times per second as metal
  droplets bridge the gap.
- **Spark.** A discharge lasts microseconds: a broadband crack (flat to
  20 kHz) plus a tiny shock (N-wave) from the heated channel, then a
  short sizzle. Air breaks down at ≈ 3 kV per mm: a 10 mm spark needs
  ≈ 30 kV. Longer spark = more energy = louder, lower crack.
- **Spark trains.** Repeated discharges make a pitch at the repetition
  rate: interrupter-driven Tesla coils 100–1000 Hz (they can play notes);
  stun devices ≈ 15–20 pulses/s (a rattling crackle); an electric fence
  energiser ≈ 1 tick per 1–1.5 s.
- **Corona.** High-voltage lines hiss and crackle in humid air, with the
  2 × mains hum underneath.
- **Lightning and thunder.** The channel heats to ≈ 30 000 K and expands
  as a shock. Close (< 100 m): a sharp crack, then rumble. Far: rumble
  only, energy mostly below 100 Hz, lasting seconds as sound arrives from
  each part of a kilometres-long channel. Delay = 2.9 s per km
  (c = 343 m/s). Audible to ≈ 15–25 km.
- **Electronics.** Fluorescent start: 1–3 starter ticks 0.3–1 s apart,
  then ballast buzz. CRT: line-scan whine 15.625 kHz (PAL) / 15.734 kHz
  (NTSC) — older listeners hear it, many younger ones do not. Photo flash
  charge: whine rising 2 → 10 kHz over 1–5 s.
- **Dispersion (the "pew").** Bending waves in a wire, spring or plate
  travel faster at higher frequency (v ∝ √f), so a struck guy-wire or
  slinky returns a descending chirp. The classic blaster sound is a
  struck tower guy-wire (Burtt, 1977). Use it for energy bolts.

## 2. Layers

| Layer | Content | Band | Rule |
|-------|---------|------|------|
| hum | 2 × mains + harmonics | 100/120 Hz + | constant under any powered thing; −30 to −40 dB |
| buzz / arc | AC re-ignition clicks | 100/120 Hz fundamental, bright | level ∝ arc length and current |
| crack | discharge | full band, < 1 ms | sync to the visible flash |
| sizzle | ionised air, burning | 3–8 kHz noise, 20–100 ms | after each crack |
| mechanical | relays, breakers, contactors | clacks (`mechanisms.md`) | power on/off moments |
| designed | sweeps, dispersion chirps, sub | any | stylised energy only |

## 3. Catalogue

| Event | Recipe | Numbers | CatID |
|-------|--------|---------|-------|
| transformer / substation | hum + buzz | 100/120 Hz + harmonics | `ELECBuzz` |
| fluorescent / neon | ticks, ballast buzz | starter ticks 0.3–1 s apart | `ELECBuzz` |
| loose wire, short | crackle + arc bursts | bursts 20–300 ms, random | `ELECArc`, `ELECSprk` |
| welding (AC stick) | arc buzz | 2 × mains, steady | `ELECArc` |
| welding (MIG) | frying crackle | 20–200 shorts/s | `ELECArc` |
| Jacob's ladder | buzz grows, breaks, restrikes | climb 0.5–2 s; gap 50–150 ms; spark | `ELECArc` |
| Tesla coil | spark train | pitch = interrupter rate 100–1000 Hz | `ELECArc`, `ELECZap` |
| static shock / spark plug | single crack | < 1 ms, 1–5 kHz sizzle tail | `ELECSprk` |
| stun device | spark train | ≈ 15–20 pulses/s | `ELECZap` |
| electric fence | tick | ≈ 1 per 1–1.5 s | `ELECZap` |
| power line corona | hiss + hum | humid weather | `ELECBuzz`, `ELECEmf` |
| breaker / power cut | clack, hum stops, fans spin down | hum ends abruptly; decays 1–5 s | `ELECMisc`, `MECHRelay` |
| lightning near | crack + rumble | crack < 100 m, rumble 2–10 s | `THUN` |
| thunder far | rumble | delay 2.9 s/km; < 100 Hz | `THUN`, `STORM` |
| EMF / pickup | coil pickup of fields | hum, whine, data chirps | `ELECEmf` |
| sci-fi energy, force field | hum + modulated tones | build on 2 × mains harmonics | `SCIEnrg` |
| zap / blaster | crack + dispersive chirp down | 4 kHz → 200 Hz in 50–150 ms | `ELECZap`, `SCIWeap` |

## 4. Making it

- AC buzz: `se.py synth arc -p mains=60 -p duration=4 --loop`;
  `-p noise=0.9` for a dirty arc, `-p noise=0.2` for a clean hum-like buzz.
- Sparks: `se.py synth arc -p mode=spark -p rate=4` (sync = first spark).
  Jacob's ladder: `-p mode=ladder -p cycle_s=1.2 -p duration=6`.
- Transformer hum: `se.py synth hum -p mains=50 -p buzz=0.4`.
- Stylised energy: start from a real layer (arc or hum) and add a designed
  one; pitch designed hums to the 2 × mains harmonics so they sit with
  the world's own hum instead of beating against it.
- Thunder: crack synced to the flash only when the strike is < 100 m;
  otherwise delay by 2.9 s per km of picture distance.

## 5. Don'ts

- A 120 Hz hum in a 50 Hz country (or the reverse).
- Thunder on the same frame as a distant flash.
- Sparks with long reverberant tails (they are microseconds; the space
  rings, not the spark).
- A constant spark loop for an arc (an AC arc is a buzz, not a crackle).
- Sci-fi energy that ignores the scene's own hum pitch.

## Sources
Magnetostriction hum at 2× mains: standard transformer acoustics (IEC
60076-10) · Plasma-loudspeaker principle (sound ∝ dP/dt of a discharge):
Bastien 1987, J. Phys. D · Paschen's law; breakdown ≈ 3 MV/m in air ·
Few 1969, J. Geophys. Res., "Power spectrum of thunder" · Rakov & Uman,
*Lightning: Physics and Effects* 2003 · short-circuit transfer rates: AWS
*Welding Handbook* · flexural-wave dispersion: Cremer, Heckl, Petersson,
*Structure-Borne Sound* · Burtt (sound design of *Star Wars*, 1977).
