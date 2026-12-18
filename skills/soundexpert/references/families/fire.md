> Read when: anything burns or ignites — candle, match, lighter, stove, campfire, fireplace, torch, burning building, wildfire, flamethrower, fireball, sizzle, extinguishing.

# Fire: roar, puff, crackle

Fire is three sounds locked to one rhythm: a **roar** (turbulent
combustion), a **crackle** (fuel bursting), a **hiss** (gas and steam).
The rhythm is the flame's own puffing, set by its size. Get the size right
and the fire reads right at any distance.

## 1. Physics

- **Puffing rate.** A buoyant flame sheds a large vortex and flares at
  f = 1.5 / √D Hz, D = base diameter in metres. Candle (1.5 cm) → ≈ 12 Hz
  flicker; campfire 0.5 m → 2.1 Hz; bonfire 2 m → 1.1 Hz; burning house
  5 m → 0.7 Hz; wildfire front 20 m → 0.3 Hz. Big fires breathe slowly.
  Drive roar level, brightness and crackle density from this one curve.
- **Roar.** Combustion noise is broadband and low: energy mostly 50–500 Hz,
  peaking lower as fires grow. Treat its band ∝ 1/√D: campfire roar up to
  ≈ 300 Hz; building fire ≤ 100–150 Hz plus sub rumble. Level rises with
  heat release; a candle's roar is inaudible.
- **Crackle.** Water and resin pockets in fuel vaporise and burst: clicks
  0.1–2 ms long, Poisson in time, sizes on a power law (many small, few
  large: crackling noise). Softwood (pine, spruce) pops more than seasoned
  hardwood; wet wood hisses and spits. Crackle density follows the puff:
  more pops on each flare.
- **Hiss.** Gas jets (burner, torch, lighter) are steady jet noise 2–8 kHz;
  steam from wet fuel or water on fire is a broadband hiss that falls in
  level as the water boils off (seconds).
- **Ignition.** Match: head friction 30–80 ms, flare (fast burst of noise,
  100–200 ms, bright), then near-silent flame. Lighter: flint wheel scrape
  10–30 ms with sparks, gas hiss, soft "fwump". Gas hob: piezo ticks
  4–6 per second until the ring catches with a low puff.
- **Fireball / deflagration.** A fuel cloud burns subsonically: a low
  "whoomp" 40–150 Hz rising over 0.3–1 s, no sharp crack (a detonation
  has a crack; a fireball does not).
- **Moving fire.** A swung torch adds a whoosh (∝ v³, `whoosh.md`) and
  flutter of the flame tail at 10–30 Hz; a flamethrower is a liquid jet
  (hiss) igniting into a roar with turbulent pulses.
- **Embers.** Cooling charcoal ticks and tinkles: small brittle bodies,
  glassy 3–8 kHz, sparse (0.1–2 per second), rising as the fire dies.

## 2. Layers

| Layer | Content | Band | Rule |
|-------|---------|------|------|
| roar | turbulent combustion | 40–500 Hz, ∝ 1/√D | modulated at 1.5/√D Hz, ±4–8 dB |
| crackle | fuel bursts | clicks 1–8 kHz | Poisson, power-law sizes, denser on flares |
| hiss | gas, steam | 2–8 kHz | steady jets; steam decays |
| structure | what is burning | creaks, cracks, collapses, glass breaks | sparse story events |
| embers | cooling fuel | tinkles 3–8 kHz | dying fires, quiet moments |
| air | draught, flare-ups | low whoosh on gusts | ties to wind (`wind.md`) |

Distance: crackle vanishes first (> 20–30 m), roar carries; a far
wildfire is rumble and wind, a close campfire is crackle and little roar.

## 3. Catalogue

| Fire | Recipe | Numbers | CatID |
|------|--------|---------|-------|
| candle | near silence, wick tick, flicker | flicker 10–15 Hz; ASMR: tiny crackle −30 dB | `FIREBurn` |
| match strike | scrape → flare → flame | scrape 30–80 ms, flare 150 ms, sync the flare | `FIREIgn` |
| lighter | wheel, spark, gas, puff | wheel 10–30 ms; cap click (mechanisms) | `FIREIgn`, `FIREGas` |
| gas hob / burner | ticks, puff, steady hiss | 4–6 ticks/s; jet 2–6 kHz | `FIREGas` |
| campfire | crackle-led, soft roar | D 0.5 m → 2 Hz puff; crackle 5–15/s | `FIRECrkl`, `FIREBurn` |
| fireplace (interior) | crackle, muffled roar, room | D 0.4–0.6 m; flue draw low hum | `FIRECrkl` |
| torch (handheld) | flutter + roar | flutter 10–30 Hz, whoosh on swing | `FIRETrch`, `FIREWhsh` |
| bonfire | roar-led, big pops | D 2–3 m → ≈ 1 Hz breath | `FIREBurn` |
| burning building | rumble, roar, structure | D 5–10 m → 0.5–0.7 Hz; collapses, glass | `FIREBurn`, `FIRETurb` |
| wildfire | rumble + wind + crowns igniting | 0.3 Hz swells, distant crackle bed | `FIRETurb`, `FIREBurn` |
| fireball / gas explosion | whoomp, roar tail | 40–150 Hz, 0.3–1 s rise, 1–3 s tail | `FIREBrst`, `FIREWhsh` |
| flamethrower | jet hiss → ignition roar | pulses at the operator's bursts | `FIREWhsh`, `FIREGas` |
| sizzle (frying, water on coals) | bubble bursts, steam | 2–10 kHz dense crackle; steam decay 1–5 s | `FIRESizz`, `FOODCook` |
| extinguish | hiss swell, steam, roar drops | roar −20 dB over 1–3 s | `FIRESizz` |

## 4. Making it

- `se.py synth fire -p size=0.5 -p crackle=1 -p duration=30 --loop` →
  campfire bed whose roar puffs at 1.5/√D and whose pops follow the flares.
  `-p size=5 -p crackle=0.3 -p roar=1.5` for a building fire; `-p size=0.02
  -p roar=0.2 -p crackle=0.3 -p hiss=0` for a hyperreal candle.
- Recorded fire is the hero for realistic picture; use the synth roar to
  extend, to set the puff rate to the flames on screen, or to fill sub.
- Sync crackles that the eye sees (a spark jumps, a log shifts); leave
  the rest to the bed.
- Under dialogue: high-pass the roar at 80 Hz and keep crackle peaks
  ≥ 15 dB under speech peaks; crackle cuts through more than its level.

## 5. Don'ts

- A puff rate that ignores the flame size (fast flicker on a huge fire).
- Evenly spaced, equal-level crackles (a clock, not a fire).
- Roar at full level on a candle or a match.
- A sharp crack on a fireball (that is a detonation).
- A short crackle loop under a long scene: loop ≥ 20 s.

## Sources
Cetegen & Ahmed 1993, Combust. Flame (puffing f ≈ 1.5 D^−1/2) · Strahle
1978, "Combustion noise", Prog. Energy Combust. Sci. · Sethna, Dahmen &
Myers 2001, "Crackling noise", Nature (power-law bursts) · Drysdale, *An
Introduction to Fire Dynamics* 2011 (flame scale, deflagration) · Farnell,
*Designing Sound* 2010, "Fire" (procedural layers).
