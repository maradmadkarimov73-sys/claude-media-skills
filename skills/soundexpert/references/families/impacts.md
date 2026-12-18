> Read when: something hits, drops, lands, bounces, breaks or scatters — and its material, size or weight must read correctly (real or stylised).

# Impacts: material, size, weight

An impact is one contact pulse into two bodies (the object and what it
hits). The ear decodes **material from decay**, **size from pitch**,
**weight from low body and the absence of bounce**, **hardness from the
brightness of the transient**.

## 1. Read the picture into numbers

| Picture | Sound parameter | Rule |
|---------|-----------------|------|
| object size L | modal pitch | f ∝ 1/L: double the size → one octave down |
| material | ring time | T60 = 2.2 / (f η): metal ≫ glass > wood > plastic > rubber |
| hardness of both | transient brightness | contact time τ: softer partner dominates |
| speed at contact | level and brightness | louder, and τ ∝ v^−1/5 → brighter |
| drop height h | first-impact speed, bounce rhythm | v = √(2gh); gaps 2v/g, shrinking by e each bounce |
| weight | low body, few bounces | heavy: e ≤ 0.2, body 40–150 Hz; light: e 0.4–0.7, no body |
| hollow vs solid | cavity resonance | hollow adds a low, longer ring (box, barrel, can) |
| surface | second body | floor material rings too: concrete dull 200–600 Hz, wood floor 100–300 Hz boomy, metal grate bright rattle |

Restitution e (bounce/impact speed ratio): rubber ball 0.8, steel on steel
0.6, glass marble on stone 0.6, brass casing on concrete 0.4–0.6, wood on
wood 0.4, plastic toy 0.3–0.5, phone on floor 0.1–0.2, sandbag 0.

## 2. Layers

| Layer | Content | Placement |
|-------|---------|-----------|
| transient | the click/crack: contact noise, 1–5 ms | on the contact frame, 0 to −1 f |
| body | the object's modes | same sample as the transient |
| weight | sub/low thump 40–120 Hz, 50–200 ms | only when the object is heavy or the moment is hero |
| surface | the floor/wall answering | −3 to −10 dB |
| debris | scatter: small bodies, Poisson, decaying rate | starts 20–80 ms after, 0.2–2 s |
| tail | space: room or designed | carries location, not weight |

Stylised hero hits (trailers, mograph) stack a designed sub boom (`se.py
synth impact` won't do this; use the procedural sub recipe in
`sources/generators/procedural.md`) under a real material transient.

## 3. Bounces, rolls and scatter

- Bounce sequence: compute it (`se.py synth impact -p restitution=0.5 -p
  height=0.8`) or match it to the frames: each bounce is a moment. Levels
  fall with v (≈ −6 dB per halving of speed).
- Tumbling objects (casings, dice, keys) hit on different edges: vary e by
  ±30 % (`-p tumble=0.35`) and amplitude by ±3 dB.
- Rolling: continuous friction texture whose rate and brightness follow
  speed + periodic bumps at circumference rate (v / (π d)). Ends in a
  slowing wobble for a coin or lid (Euler's disk: rate *rises* as it settles).
- Debris: 5–40 small contacts, Poisson rate falling exponentially
  (τ 0.2–0.6 s), sizes 10–30 % of the main object (pitch 3–10× higher).

## 4. Material quick table

| Material | Transient | Body band | T60 (5 cm part) | CatID |
|----------|-----------|-----------|-----------------|-------|
| steel, held | bright, 6–12 kHz | 1.5–6 kHz partials | 0.3–0.5 s | `METLImpt` |
| cast iron / heavy steel | mid-bright | 300 Hz–2 kHz | 0.5–1.5 s | `METLImpt` |
| aluminium | bright, short | 1–4 kHz | 0.2–0.4 s | `METLImpt` |
| glass | very bright, pure | 1.5–6 kHz, inharmonic | 0.5–1 s | `GLASImpt` |
| ceramic | bright, slightly dull | 1–5 kHz | 0.3–0.6 s | `CERMImpt` |
| wood | knock, no top | 300–1500 Hz | 0.03–0.1 s | `WOODImpt` |
| plastic | dull click | 800 Hz–3 kHz | 0.01–0.05 s | `PLASImpt` |
| cardboard | papery thud | 150–800 Hz + noise | < 0.03 s | `PAPRImpt` |
| rubber | thud | 100–500 Hz | very short | `RUBRImpt` |
| flesh / body | low thud + cloth | 80–400 Hz | short | `FGHTImpt`, `FGHTBf` |

## 5. Don'ts

- Glass that does not ring, metal that does not ring, wood that rings.
- A small object with a sub layer (wrong size) — unless the style says hyperreal.
- Bounces with random gaps (physics is geometric, the ear knows).
- Debris starting on the impact frame (it follows, 20–80 ms).
- Same file for every bounce.

## Sources
Restitution values: typical measured coefficients (engineering tables) ·
Hertz contact: Johnson, *Contact Mechanics* · material perception from decay:
Wildes & Richards 1988; Klatzky, Pai, Krotkov 2000 (decay → material) ·
size from pitch: Grassi 2005 · README kernel.
