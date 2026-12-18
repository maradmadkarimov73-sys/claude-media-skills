> Read when: picture shows a gun handled — reload, magazine in/out, slide or bolt rack, pump, revolver, chamber check, casings — or a shot needs its mechanical layer (games, trailers, action, toy/sci-fi weapons).

# Firearms handling (foley for media)

Handling sounds are mechanisms (`mechanisms.md`): sentences of steel and
polymer contacts. Audiences know them from film, not from life — clarity
and rhythm matter more than authenticity of one model. Recordings of the
real weapon are the hero for realistic work (`GUNMech`, `GUNHndl`); synthesis
(`se.py synth rack|pump|mag|shell|latch`) is a layer, a placeholder, or the
hero for stylised and sci-fi picture.

## 1. Sentences and timings (measure the picture; these are typical)

| Action | Sentence (hero in bold) | Timing |
|--------|------------------------|--------|
| magazine out | button click · catch release · slide-out friction · drop · **land** (or hand catch) | release +10–15 ms; fall t = √(2h/g): 0.45 s from 1 m |
| magazine in | approach (cloth/hand) · slide in well 80–200 ms · **seat + catch snap** · optional palm slap | catch 2–6 ms after seat |
| pistol slide rack | unlock · pull 80–140 ms (friction, spring load) · rear stop · hold 0–200 ms · spring return 20–35 ms · **slam into battery** | return is 3–5× faster than the pull |
| rifle charging handle / bolt | pull 100–200 ms · rear clack · release · **bolt home** (lower, heavier than pistol) | bolt carrier lower: body 150–400 Hz |
| bolt action | handle up (cam, 40 ms) · back (long scrape 150–250 ms) · forward · **handle down (lock)** | 4 contacts; lock is the hero |
| pump action | back stroke 70–100 ms · rear clack · forward stroke 60–90 ms · **front clack** | "chk-CHK": front clack +3 dB over rear |
| revolver | latch · cylinder swing out · ejector stroke · casings fall · speed-load · **cylinder close** · hammer cock (pawl ratchet click) | cocking: 2–3 clicks over 80–150 ms |
| chamber check | slide pull 30 % · look · release (short slam, −4 dB vs full rack) | — |
| bolt/slide lock open (empty) | last shot · slide locks back (one sharp clack, no return) | the "empty" tell: no slam |
| safety / selector | small detent click, 3–6 kHz, 15–30 ms | engage +0 f |
| casings | brass, small: rings 5–9 kHz, bounces e ≈ 0.4–0.6, 3–6 bounces | `shell -p count=N` |

## 2. Layer anatomy of a hero reload contact

| Layer | Content | Band | Notes |
|-------|---------|------|-------|
| transient | steel-on-steel contact | 3–10 kHz | τ ≤ 0.1 ms; keep 1–3 ms ahead of the body if you stack files |
| body | the part (slide, bolt, mag) | 400 Hz–3 kHz | steel η × 3 (held): T60 60–150 ms |
| weight | frame/receiver ring + low thunk | 100–300 Hz | only on the seat/slam; sells mass |
| polymer | frame/mag in plastic | 800 Hz–2.5 kHz | short, dull; modern pistols are half polymer |
| hand/cloth | grip, glove, sleeve | 1–6 kHz noise | 6–12 dB under; makes it human |

Rifles and shotguns: + weight layer, longer travel, wood or polymer
furniture. Pistols: tighter, brighter, shorter. Toys and airsoft: plastic,
no weight layer, higher pitch (size ½ → +1 octave).

## 3. Rhythm sells competence

- Trained hands are fast and even: mag out → mag in → rack in 1.2–2.0 s
  total, contacts evenly spaced. Panic or injury: irregular gaps, fumbles
  (extra small contacts), a missed seat (seat, then a second harder slap).
- In games, the reload has two read-points: the **mag seat** (ammo is in)
  and the **slam** (ready to fire). Both must be unmistakable at −20 dB
  under combat; nothing else in the reload may compete.
- Keep the reload in one stereo position (weapon-locked); casings may scatter.

## 4. Shot anatomy (context; the shot itself is a separate cue)

| Component | What | Band / time |
|-----------|------|-------------|
| mechanical | hammer/firing pin, action cycling | 2–8 kHz clicks, 0–40 ms |
| muzzle blast | expanding gas: the boom | broadband, peak 200–1000 Hz, 2–5 ms rise |
| supersonic crack | the bullet's shock wave (N-wave), only downrange | 1 ms, very bright |
| low body | designed weight (sub 40–80 Hz) | 100–300 ms |
| tail | the space: room slap 20–80 ms, outdoor echoes 0.3–3 s | defines the location |

Indoor: short, dense slap; outdoor: dry crack + delayed echoes from
buildings/hills (delay = 2·distance / 343 m/s). Suppressed: the mechanical
layer becomes the hero. Automatic fire: cycle rate 600–900 rounds/min =
10–15 shots/s; round-robin every shot, never loop one file.

## 5. Search and synth

- CatIDs: `GUNMech` (actions), `GUNHndl` (handling), `GUNPis`/`GUNRif`/
  `GUNShotg`/`GUNAuto` (shots), `BLLTShel` (casings), `MECHLtch`, `METLHndl`.
- Words: rack, charge, chamber, slide release, mag drop, mag insert, bolt
  forward, pump, cock, dry fire, handling, close, foley.
- Synth (`se.py synth`): `rack` (pistol; `-p size=2.0 -p back_ms=160` for a
  rifle bolt), `pump`, `mag -p action=insert|eject`, `shell -p count=3`,
  `latch` for selectors and cylinder close, `ratchet -p rate_hz=30 -p
  duration=0.12` for a hammer cock. Every contact time is in `marks`.

## 6. Don'ts

- Reload so loud it rivals the shot (keep the slam ≥ 6 dB under a shot).
- Casings ringing like bells (brass casings ring, but under 0.5 s).
- One "reload" file stretched to the animation (re-time each contact).
- Slide pull and return at the same speed.
- Reverb on handling in a tight interior shot (it is close to the camera).

## Sources
Bounce and fall physics: README kernel · cyclic rates: manufacturer specs
(typical 600–900 rpm) · shot components: standard film/game weapon sound
design practice (layered mechanics, blast, body, tail); speed of sound 343 m/s.
