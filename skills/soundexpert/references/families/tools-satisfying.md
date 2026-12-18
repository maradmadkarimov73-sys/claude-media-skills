> Read when: hand or power tools on screen (wrench, ratchet, screwdriver, drill, saw, tape measure, stapler, clamp, cutter), restoration/making/cleaning videos, or "oddly satisfying" content where things fit, cut, lock, or work perfectly.

# Tools and satisfying work

Tools are mechanisms (`mechanisms.md`) plus a *material being worked*.
Two bodies: the tool and the workpiece. The satisfaction is in the
workpiece giving way exactly as it should.

## 1. Hand tools

| Tool | Sentence | Numbers | Synth / CatID |
|------|----------|---------|---------------|
| socket ratchet | pawl clicks while the handle swings back; silent drive stroke | 72-tooth head: 5° per click; a 60° back-swing = 12 clicks in 0.3–0.5 s → 25–40 Hz | `ratchet -p rate_hz=30 -p duration=0.4 -p jitter=0.02` · `MECHRtch` |
| wrench on bolt | metal contact, bolt creak (stick-slip) under torque, sudden release "crack" | release: one sharp transient, then free spin friction | `latch` + library `METLFric` |
| screwdriver | tip seats (click), thread friction bumps 1 per turn of pitch, final seat squeak | turn rate 1–3 rev/s | `ratchet -p rate_hz=2` + `latch` |
| hammer & nail | strike: steel head + nail ring (high, 3–6 kHz) + wood body; pitch rises as the nail shortens | final blow: dull, no ring (seated) | `impact -p material=steel -p size=0.5` + wood body |
| tape measure | blade out: fine ratchet-ish rasp; retract: whirr accelerating then **slap** into the case | retract 0.3–0.8 s, slap is the hero | `drag` + `latch -p material=plastic` |
| stapler | press travel, staple drive (crunch through paper), **anvil clack**, return spring | 60–120 ms total | `latch -p material=steel -p travel_ms=60` |
| clamp / vise | screw turns (thread bumps), jaws meet (seat), final squeeze creak | — | `ratchet -p rate_hz=4` + `latch` |
| utility knife | blade slider detents (click per segment), cut: friction tearing | 5–8 detents | `ratchet -p rate_hz=12 -p duration=0.4` |
| scissors | pivot squeak + two-blade shear (rising friction, snip at close) | snip 10–20 ms | library `OBJOffc`, `PAPRRip` |
| zip tie | ratchet teeth at pull speed: 1.27 mm pitch @ 0.2 m/s ≈ 160 Hz buzz-click | pitch rises as you pull faster | `ratchet -p rate_hz=60 -p accel=80` |

## 2. Power tools

| Tool | Drive | Load behaviour | Synth / CatID |
|------|-------|----------------|---------------|
| drill / driver | motor whine 1–3 kHz, gearbox mesh; clutch: rapid clicks when torque limit hits (10–25/s) | under load: rpm sags 10–30 %, pitch falls | `motor -p rpm=1500 -p teeth=18` · `TOOLPowr` |
| impact driver | motor + hammer anvil: 30–50 impacts/s under load (rattle-buzz) | idle = smooth whine; load = brutal buzz | `motor` + `ratchet -p rate_hz=45` |
| angle grinder | 10 000–12 000 rpm whine; on metal: spark hiss, pitch drop with pressure | spin-down 2–4 s whistling | `motor -p rpm=11000 -p slots=12 -p spin_down=3` · `METLFric` |
| circular / table saw | blade whine (teeth × rpm / 60 = 2–5 kHz), cutting: roar + wood screech | exit: pitch springs back up | `motor` + library `WOODFric` |
| jigsaw / reciprocating | stroke rate 40–50 Hz buzz | — | `motor -p slots=1 -p rpm=2800` |
| nail gun (pneumatic) | trigger click, **drive bang**, exhaust hiss | 50 ms bang, hiss 150 ms | `hiss` + `impact` · `TOOLPneu` |
| heat gun / blower | fan blade-pass + air noise | steady | `motor -p slots=8` + `wind` bed |

**Load physics:** a motor under load slows; every component slows together
(mesh, whine, blade-pass). Automate rpm, not volume. Release = rpm springs
back over 0.1–0.4 s. Sync the load start to the contact frame.

## 3. The satisfying checklist (macro, restoration, making, cleaning)

1. **Every visible contact gets a sound**, scaled to its size. A 2 mm part
   gets a high, short click; a 2 kg part a low thud. Size → pitch (f ∝ 1/L).
2. **The fit is the hero.** When parts mate (lid seals, part snaps in,
   blade seats), cut everything else for 100–300 ms; the fit is 3–6 dB over
   the rest, drier, lower, shorter tail.
3. **Material honesty.** Paint scraping, rust grinding, wood planing: the
   friction texture follows speed and pressure on screen frame by frame.
   Speed up → brighter and louder; pause → silence.
4. **Regularity where the tool is regular.** Ratchets, detents, sewing
   machines, stamping: ≤ 1–2 % timing spread. Hand motion: 5–10 %.
5. **Clean, close, dry.** No reverb beyond a small room; room tone ≥ 30 dB
   under the contacts; high-pass room tone at 80 Hz.
6. **Sound off before the cut.** Let the last contact's tail finish (≤ 150
   ms) before a picture cut; the next shot's first contact starts clean.
7. **Music**: minimal or none during the work; when present, contacts land
   on its grid only if the picture already does.

## 4. Speed-ramped and time-lapse footage

- Real-time sound over sped-up picture is wrong: rhythms must match the
  picture rate (×4 speed → clacks ×4).
- Above ~×4, replace discrete contacts with a texture (grain cloud) and keep
  only the hero contacts discrete.
- Slow motion: drop pitch by the slow-down factor only for the hero, or use
  designed slow sounds; never pitch a whole bed down 2 octaves.

## 5. Don'ts

- Generic "workshop ambience" carrying the scene while visible contacts are
  silent.
- Power tool at constant pitch through a cut (load must change it).
- Same click file for a 1 cm and a 10 cm part.
- Music masking the fit moment.

## Sources
Ratchet tooth counts and impact-driver rates: manufacturer specs (typical) ·
zip-tie pitch: common 1.27 mm (0.05 in) · motor-under-load behaviour:
DC motor torque–speed curve · README kernel for modes and size scaling.
