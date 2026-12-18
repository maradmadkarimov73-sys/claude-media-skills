> Read when: a voice without words is needed — efforts, breaths, grunts, screams, animals, monsters, dragons, aliens, small cute creatures, insects, wings — or a creature must sound a specific size, mood or species.

# Creatures and vocals

Every voice is a **source** (vocal folds, syrinx, wings, stridulation)
through a **filter** (the vocal tract). The source sets pitch and
roughness; the tract sets **formants**, and formants tell the listener
the creature's size. Design the two separately.

## 1. Physics

- **Formants from tract length.** A tract of length L (glottis to lips)
  is a tube closed at one end: F_n = (2n − 1) · c / (4L), spacing
  ΔF = c / (2L). Adult man 17.5 cm → 490, 1470, 2450 Hz (ΔF 980 Hz);
  child 12 cm → ΔF 1.4 kHz; large dog 25 cm → 690 Hz; lion-size 35–40 cm
  → 430–490 Hz; a 1 m dragon → ΔF 170 Hz. Vowels move F1–F3 around
  these; the spacing stays.
- **Size is formant spacing.** Across mammals, tract length tracks body
  size and listeners judge size from formant spacing more reliably than
  from pitch. Halving ΔF reads as roughly twice the length.
- **Pitch is the source.** f0 depends on vocal-fold length and tension,
  only loosely on body size: men 85–155 Hz, women 165–255 Hz, children
  250–400 Hz; screams 500–3000 Hz; cat purr ≈ 25 Hz; elephant rumble
  10–35 Hz (infrasonic fundamental, audible harmonics); lions roar with
  f0 down to ≈ 40–200 Hz.
- **Pitch-shifting moves both.** Shifting a voice down by an octave halves
  f0 *and* ΔF: it reads as a slowed tape, not a big animal. Shift formants
  (tract) and pitch independently: big creature = low ΔF, f0 low-to-mid.
- **Nonlinear phenomena.** Subharmonics (period doubling), biphonation
  and deterministic chaos appear when folds are driven hard: growls,
  roars, screams. They signal arousal and threat. Roughness (amplitude
  modulation 30–150 Hz) is what makes a scream alarming.
- **Motivation-structure rule.** Hostile = low, broadband, harsh;
  fearful or friendly = high, tonal, clean. Cute = high f0, short calls,
  rising contours, wide formant spacing (short tract), no roughness.
- **Duration scales too.** Larger animals make longer, slower calls; small
  ones short, fast, repeated. Stretch timing with size, not only pitch.
- **Breath.** Rest 12–20 breaths/min (inhale 1–1.5 s, exhale 1.5–2.5 s);
  after exertion 30–50/min; panting dogs 300–400/min. Breath is noise
  through the same tract: it carries the formants.
- **Insects and wings.** Wing tone = wingbeat rate: mosquito 300–600 Hz,
  honeybee ≈ 230 Hz, housefly ≈ 190 Hz, hummingbird 40–80 Hz (hum),
  pigeon 5–8 flaps/s (claps). Cricket chirp rate rises with temperature
  (Dolbear: °F ≈ 40 + chirps per 15 s, snowy tree cricket).
- **Birds.** The syrinx has two sides: two independent voices, fast
  frequency sweeps (kHz in tens of ms) no mammal can make.

## 2. Layers (creature)

| Layer | Content | Rule |
|-------|---------|------|
| core voice | the source: an animal or human performance, or `voice` synth | sets pitch contour and emotion |
| size | formant shift / tract length | ΔF = c/(2L) from the creature's head-to-chest length |
| texture | growl, rattle, subharmonics, distortion | more for aggression and size |
| breath | inhale before, exhale tail | keeps it alive; same tract |
| articulation | mouth: wet clicks, teeth, lip smacks, throat | close-ups; sync to jaw |
| body | footsteps, scales, armour, wings | from `footsteps-cloth.md`, `impacts.md` |
| sweetener | sub boom on big roars, designed tails | hero moments only |

Chimeras: build a creature from 2–4 animal sources aligned on the jaw
opening (e.g. a big cat roar for the core, a pig squeal for the peak, a
walrus or camel for the throat). Match their pitch contours before
layering; mismatched contours read as several animals.

## 3. Catalogue

| Voice | Numbers | Recipe | CatID |
|-------|---------|--------|-------|
| human effort (lift, push, hit) | f0 100–200, 100–400 ms, glottal onset | `voice -p f0=130 -p vowel=a -p duration=0.25 -p rough=0.2` | `VOXEfrt` |
| pain, hurt | f0 rising-falling, breathy | `voice -p f0=200 -p f0_end=140 -p breath=0.4` | `VOXEfrt`, `VOXReac` |
| scream | f0 500–3000, roughness 30–150 Hz | library performance + roughness | `VOXScrm` |
| breath, panting | rates above; tract formants | library, `HMNBrth` | `HMNBrth` |
| small cute creature | f0 400–1200, tract 4–8 cm, rising | `voice -p f0=700 -p f0_end=950 -p tract_cm=6 -p duration=0.2` | `CREASmall`, `TOONVox` |
| dog-size beast | tract 20–30 cm, f0 100–300, growl | `voice -p f0=110 -p tract_cm=25 -p rough=0.6` | `CREABeast`, `ANMLDog` |
| monster | tract 50–100 cm, f0 50–90, chaos | `voice -p f0=65 -p f0_end=45 -p tract_cm=70 -p rough=0.8 -p breath=0.4` | `CREAMnstr` |
| dragon / giant | tract 100–200 cm, f0 30–60, long | as monster + sub sweetener, duration 2–4 s | `CREADrgn` |
| alien | non-mammal: syrinx-like sweeps, two voices | two `voice` layers, fast f0 glides | `VOXAlien`, `CREAEthr` |
| insect swarm | wing tones 150–600 Hz, many detuned | library, or many short `voice` with rough=0 | `CREAInsc`, `ANMLInsc` |
| wings | flap rate by size; feathers = cloth-like grains | `cloth -p fabric=nylon` per flap for big wings | `WINGBird`, `WINGCrea` |
| robot / vocoder | tonal source, fixed formants | `voice -p rough=0` + designed processing | `ROBTVox` |

## 4. Making it

- Set L from the picture (mouth-to-chest of the creature, roughly 0.3–0.5
  of head-plus-neck length), then f0 from mood (low hostile, high cute),
  then roughness from arousal. `se.py synth voice` renders the source-
  filter model directly: use it as a guide track, a texture layer, or the
  hero for stylised creatures.
- For recorded sources: pitch-shift for mood, formant-shift for size;
  slow time-stretch for bigger creatures (10–30 % longer per octave of
  size change). Keep breaths in the same formant shift as the voice.
- Sync: open-mouth frame = voice onset (0 to +1 frame: vocals may lag
  slightly, unlike impacts); jaw close = cut-off.
- Variation: no repeated vocal in a scene; build 6–10 variants per
  creature (contour, length, roughness).

## 5. Don'ts

- A pitched-down human as a monster (both f0 and formants moved: slow tape).
- Formants that disagree with the creature's size on screen.
- Growls on cute creatures; clean tones on threats (unless subverting).
- Breaths that loop with identical timing.
- Every vocal at the same length regardless of size.

## Sources
Fant, *Acoustic Theory of Speech Production* 1960 (source-filter) ·
Titze, *Principles of Voice Production* 1994 (f0 ranges) · Peterson &
Barney 1952, JASA (vowel formants) · Fitch 1997, JASA (formant dispersion
and body size) · Reby & McComb 2003, Anim. Behav. (red deer) · Smith,
Patterson et al. 2005, JASA (size perception from vocal-tract length) ·
Fitch, Neubauer & Herzel 2002, Anim. Behav. ("Calls out of chaos") ·
Arnal et al. 2015, Curr. Biol. (scream roughness) · Morton 1977, Am. Nat.
(motivation-structural rules) · Herbst et al. 2012, Science (elephant
infrasound) · Dolbear 1897, Am. Nat. (cricket thermometer).
