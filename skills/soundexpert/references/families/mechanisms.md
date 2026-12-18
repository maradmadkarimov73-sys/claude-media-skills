> Read when: a part moves and locks — latch, lock, switch, lever, detent, hinge, lid, cap, buckle, clasp, slider, dial, spring — or a shot must feel precise, engineered, "satisfying".

# Mechanisms: parts that work

A mechanism sound is a **sentence of contacts**, not one sound. Spot the
sentence, give every word its physics, make the last word the loudest.

## 1. The grammar: actuate → travel → engage → seat → settle

| Phase | What happens physically | Sound | Typical time | Level vs seat |
|-------|------------------------|-------|--------------|---------------|
| actuate | finger/tool meets the part, unlock, button | soft contact, small click | 0 | −12 to −18 dB |
| travel | part slides / rotates against guides, spring loads | friction: noise rising with speed, bumps at `speed / spacing` | 20–300 ms | −15 to −25 dB |
| engage | pawl/ball rides over a detent, cam passes centre | small sharp click | 60–80 % of travel | −6 to −10 dB |
| seat | part hits its stop: the state changes | the hero contact: widest band, lowest body | end of travel | 0 dB (sync) |
| settle | micro-bounce, spring ring, housing ring | 1–3 tiny contacts 3–15 ms later; short ring | +3–40 ms | −12 to −20 dB |

Rules:
- **Sync the seat**, not the start. The eye locks where motion stops.
- The engage click sits 5–30 ms *before* the seat when travel is fast.
  Hearing both gives the "click-CLACK" that reads as engineered.
- Travel friction is optional for small parts (< 1 cm, < 30 ms) — the ear
  merges it into the transient. Keep it for anything the eye watches move.
- Reversal (unlock, open) uses the same parts in reverse order, with the
  seat replaced by a *release*: the hero is at the start, lighter (−3 to
  −6 dB), brighter, with a spring ring after it.

## 2. Mechanism catalogue

| Mechanism | Sentence | Hero numbers | Synth start |
|-----------|----------|--------------|-------------|
| push latch (cabinet, case clasp) | press · travel 30–60 ms · seat · settle | plastic or zinc body 1–3 kHz, T60 30–80 ms | `latch -p material=plastic` |
| deadbolt / key lock | key in (scrape, pin clicks 5–6 at 15–30 ms), turn (cam friction), bolt throw (seat) | bolt steel, low housing ring 300–800 Hz | `latch -p size=1.6 -p travel_ms=120` + `ratchet` pins |
| toggle switch (heavy) | lever over centre: spring snaps it, contact | snap 1–2 ms rise, 2–5 kHz | `latch -p travel_ms=15` |
| rocker / light switch | press, click, plastic housing ring | 2–4 kHz click, 40 ms tail | `click -p release_ms=0 -p size=1.2` |
| rotary dial / knob detents | n detents per turn × turns/s | 24–48 detents/rev; 5–20 clicks/s | `ratchet -p jitter=0.01 -p housing=aluminium` |
| ratchet / zip tie | pawl lifts then drops per tooth | rate = teeth passed /s; 10–40 Hz | `ratchet` |
| hinge (door, lid, laptop) | creak = stick-slip: 100–600 Hz pulse train, rate ∝ speed | creak rate 20–80 Hz | library `DOORCreak`, `WOODFric` |
| sliding drawer / rail | ball-bearing roll (fine bump noise), end stop | bumps at speed / 3 mm | `rack -p gap_ms=0` |
| spring | stretch/compress: dispersive "boing" (high falls to low 200–20 ms) | coil T60 0.3–1 s | library `TOONBoing` (cartoon) or `METLTonl` |
| buckle / carabiner gate | gate opens (spring), clip in, gate snaps shut | snap is the hero, steel 3–6 kHz | `latch -p size=0.6` |
| bottle cap / lid twist | thread friction bumps, seal pop, final seat | threads 3–6 bumps/turn | `ratchet -p rate_hz=8` + `latch` |
| pen click | plunger, cam rotates, seat; release returns | two clicks 80–150 ms apart | `click -p release_ms=120 -p size=0.4` |
| camera shutter (mech.) | mirror up, curtains, mirror down | 2–4 contacts over 40–120 ms | `latch` ×2 + `click` |
| watch / clock | escapement tick-tock: 2 ticks per period, alternating timbre | 5–8 beats/s (18 000–28 800 vph) | `ratchet -p rate_hz=6 -p jitter=0.002` |

## 3. Materials: the decay is the material

| Reads as | Body | T60 of the seat | Contact |
|----------|------|-----------------|---------|
| premium metal | steel/brass, small | 80–250 ms, clean partials | τ ≤ 0.1 ms: bright to 10 kHz |
| tool steel, heavy | steel, larger, held | 40–120 ms (hand damps) | bright, plus low body 150–400 Hz |
| die-cast / zinc | iron-like, damped | 20–60 ms | mid-bright |
| good plastic (ABS, PC) | plastic | 15–40 ms | 0.2–0.3 ms: dark above 4 kHz |
| cheap plastic | plastic, thin, rattly | 10–25 ms + 1–2 loose buzzes | dull, add a tiny rattle 5–15 ms later |
| wood | wood | 20–60 ms, 300–1500 Hz | 0.5 ms: no top end |

Premium = fewer, cleaner partials, controlled decay, nothing loose. Cheap =
a second uncorrelated rattle, buzz, or a too-long hollow ring.

## 4. Design recipe (any mechanism)

1. Write the sentence with times measured from the picture (frame-step the
   motion; the seat is where it stops).
2. Choose the hero body: material + size → pitch and T60 (README kernel).
3. Build layers: `transient` (the click, 2–8 kHz), `body` (the part, 300 Hz–
   2 kHz), `sweetener` (housing/low thunk 80–250 Hz, only for heavy or
   premium), optional `tail` (spring ring, ≤ 150 ms).
4. Place: seat on the frame (0 to −1 f); engage/actuate by measured offset.
5. Level: seat 0 dB, engage −8, travel −20, settle −15; check that the
   travel never masks the click (high-pass friction at 400 Hz if it does).
6. Repeats: same part = same timbre, vary ±1 dB and ±1–2 % pitch; different
   parts (two latches) = different size, not different material.

## 5. Oddly-satisfying shots (macro, ASMR, product)

- One sound per visible contact. No music during the hero contact, or duck
  it ≥ 10 dB for 300 ms.
- Exaggerate close: +3–6 dB in 2–5 kHz on transients, sub thump only on
  the final seat (60–120 Hz, 40–80 ms) for heavy objects.
- Leave 100–300 ms of near-silence (room tone only) before the final click.
- Perfect regularity for machined rhythms (≤ 1 % jitter) — the regularity
  *is* the satisfaction. Organic things (hand, food) keep 5–10 %.
- Never reverb tails > 200 ms on contacts; space comes from a quiet room
  tone, not reverb.

## 6. Don'ts

- A single "click" sample for a 4-phase mechanism.
- The seat quieter than the travel.
- Tails ringing after a lock "locked" (reads as broken).
- The same file for open and close (direction and hero position differ).
- Cartoon boings on serious hardware.

## Sources
Rossing, *The Science of Sound* (modal decay, loss factors) · van den Doel,
Kry, Pai, "FoleyAutomatic" 2001 · Farnell, *Designing Sound* 2010 ·
watch escapement rates: standard horology (vph). See `README.md` kernel.
