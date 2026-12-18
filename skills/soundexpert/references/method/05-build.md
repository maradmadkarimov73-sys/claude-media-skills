> Read when: turning sourced files into placed, layered, synced cues — after Source, before Level.

# 05 · Build — layer, slot, sync, vary, organise

## 1. Anatomy of one designed sound

A hero sound is 2–4 layers sharing one `group`; each cue has `layer`.

| Layer | Job | Typical length | Band it owns | Where to get it |
|-------|-----|----------------|--------------|-----------------|
| `transient` | the click that sells sync; tells the ear *when* | 5–40 ms | 2–8 kHz (crack, tick, snap) | close-mic impacts, clicks, snaps, rimshots |
| `body` | the weight; tells the ear *what* and *how big* | 80–400 ms | 60–800 Hz (thud, punch, tone) | the main literal sound, tuned hits, kicks |
| `tail` | the space and decay; tells the ear *where* | 0.3–3 s | full, but quieter, filtered | reverb, debris, rumble, ring-out, sub drop |
| `sweetener` | the character; tells the ear *what kind* | any | a narrow slot others leave free | metaphor/musical layer: shimmer, animal, glass, whoosh-in |

Rules:

- **Weight 3**: 1 layer. **Weight 2**: 1–2. **Weight 1**: 2–4. Never > 4
  audible layers; past that you get mud (Murch: two-and-a-half).
- Every layer must earn its place: mute it — if nothing is lost, delete it.
- Phone-first platforms: the body needs harmonics above 150 Hz; a pure
  40–60 Hz sub disappears. Add a 150–400 Hz knock or saturate the sub.

## 2. Frequency slotting (layers of one sound)

1. Give each layer a home band (table above). High-pass the body at
   30–40 Hz; high-pass the transient at 1–2 kHz; low-pass the tail if it
   fights the next event.
2. Only one layer owns the sub (< 80 Hz). Two subs = phase mud and wasted
   headroom.
3. Layers clash in the same band? Cut 3–6 dB in the weaker one at that band,
   or drop it.
4. Against VO: dip 2–4 kHz on SFX layers by 3–6 dB while words play
   (bus ducking itself is set at Level).
5. Against music: pitch tonal layers to the key (±1–3 semitones to fit) or
   use unpitched noise layers.

## 3. Time slotting (layers of one sound)

- Align all layers on the **sync instant** (each file's own `sync_point_s`).
- Then offset intentionally:
  - `transient` 0 ms (the anchor).
  - `body` 0 to +10 ms (a few ms late thickens; > 15 ms flams — two hits).
  - `sweetener` (whoosh-in, suck, riser) *ends* at 0 ms: it lives before.
  - `tail` starts 0 to +30 ms; fade-in 5–20 ms to hide its own attack.
- Check phase/flam: solo transient + body; if you hear two hits, nudge in
  1 ms steps, or cut the body's own attack with a 5–10 ms fade-in.

## 4. Sync: offsets per moment kind

Find each file's `sync_point_s` with `scripts/se.py onsets <file>` (the
strongest onset for impacts; the peak of the envelope for whooshes and risers
— whoosh peaks are not onsets; read the loudest 50 ms). Then set
`anchor.offset_ms` relative to the moment's frame. Negative = sound earlier.

| Moment kind | Sync instant in the sound | `offset_ms` (default → range) |
|-------------|---------------------------|-------------------------------|
| `impact` | transient onset | 0 → −20…0 (never > +20) |
| `appear` (pop) | transient onset | 0 → −20…0 |
| `appear` (slide/scale) | swish peak at arrival frame | 0 at arrival; swish start = motion start |
| `disappear` | onset at the leave frame | 0 |
| `move` (whoosh/pass-by) | loudness peak | at the fastest/closest frame; −2 f for fast whips |
| `move` → arrival hit | hit onset | 0 at arrival |
| `transform` | riser top / hit onset | riser top at settle frame, hit 0 |
| `text` slam | transient onset | 0; type-on ticks 0 per word |
| `ui` | click onset | 0 → −10…0 (UI must feel instant) |
| `cut` (hit) | onset | 0 at first frame of new shot |
| `cut` (whoosh across) | loudness peak | −1 to −2 f before the cut |
| `beat` reveal / stinger | onset | 0; preceded by silence ≥ 6 f |
| `rhythm` | onset | on the music grid even if picture is ±1 f off |
| `place` | ambience start | prelap −300…−2000 ms, crossfade 10–40 f |
| `silence` | the cut-off | 0 (hard) or a 2–6 f fade for a soft drop |

Why lead and never lag: humans detect sound *lagging* picture worse than
leading in the lab, but editors hear ±½ frame, picture chains (displays,
streaming) often add video delay that makes audio arrive later in practice,
and a transient late by a frame reads as rubbery. Tolerances in
`craft/sync.md`.

Absolute time is derived: `moment.t + offset_ms/1000 − sync_point_s`.
Never store it. If the result is < 0, trim the head (`trim.in_s`) instead.

## 5. Variation and round-robin

Any sound used ≥ 2 times in a piece varies. Per repeat, change at least two:

| Parameter | Range |
|-----------|-------|
| Alternate file (round-robin) | 3 files minimum for repeats; 5+ for footsteps, typing, UI ticks used > 10 times |
| Pitch | ±1–3 semitones (`pitch_semitones`); musical treatments: move by scale degree, not random |
| Gain | ±1–2 dB (`gain_db`) |
| Start trim | skip 0–30 ms into textures (`trim.in_s`) |
| Layer swap | change only the sweetener; keep transient+body consistent for identity |

Rules:

- Never the same file twice in a row (no-immediate-repeat).
- Pitch beyond ±3 st changes perceived size and material; use it on purpose
  (smaller element → higher), not as variation.
- Series (6 bullets popping): rising pitch steps (scale degrees or +1 st each)
  read as progress; random reads as noise.
- Games: variation lives in the engine's random/sequence containers;
  see the engine adapter (`adapters/<engine>.md`).

## 6. Fades, trims and edges

- Every cue that does not start on a transient: fade-in ≥ 5 ms (clicks).
- Every cue cut before its natural end: fade-out 20–200 ms; tails 200–800 ms.
- Ambience edges at cuts: 10–40 frame crossfades, or hard cut *with* a hit
  covering it.
- Trim silence heads with `trim.in_s`; keep `sync_point_s` measured in the
  **untrimmed** file. The file's start sits at the derived time; the trim only
  stops its head from playing, so sync never moves. (If you bounce a new
  trimmed file instead, re-measure `sync_point_s` on the new file.)

## 7. Pan and space (stereo)

- Hero transients and UI: centre (pan 0) unless the object is clearly at a side.
- Moves across frame: pan follows motion, −0.6 → +0.6; full ±1 sounds detached.
- Tails/ambience: wide; never pan dialogue.
- Space is consistent per shot: one reverb character per place.

## 8. Naming and organising the session

- Cue ids: `c<moment-number><letter>`: `c07a` transient, `c07b` body,
  `c07c` tail for moment `m07`; `group: "m07-hit"`. Never renumber.
- Rendered/processed files: `<cue-id>_<UCS CatID>_<short-desc>.wav`, e.g.
  `c07b_IMPCWood_table-thud.wav`. Library naming rules:
  `references/sources/organising.md`.
- Folder beside the project: `sound/` with `src/` (originals, untouched),
  `edit/` (trimmed/processed), `bounce/` (mixes). Never overwrite `src/`.
- Track order (any tool): `DX · MUSIC · SFX hero · SFX support · SFX texture
  · UI · AMB`. One role per track; layers of a hero on adjacent tracks.
- Status: set `placed` when `file`, `sync_point_s` and anchor are final.

## 8b. Music cues conformed to the cut

- Music is a set of cues (`role: music`), each anchored to a moment: start
  on a section's first frame or prelap, end on a `silence` or `beat` moment.
- Edit music so **downbeats land on real picture beats** (cuts, impacts,
  logo lock) within ±1 frame: compute `beat_s = 60 / BPM`, cut or stretch
  at bar lines, crossfade 10–50 ms on edits.
- **Stop music where the story holds its breath** (reveal, realisation,
  pre-peak): hard stop on a bar end or 6–12 f fade, then let SFX or silence
  carry; resume on the next section's downbeat.
- Never a constant bed under the whole piece unless the style requires it.

## 9. Build checklist (before Level)

- [ ] Every hero is 2–4 layers, each audible-when-soloed, none redundant.
- [ ] One sub owner per moment; nothing important only below 150 Hz on phone.
- [ ] Every sync point measured, not guessed; offsets from §4.
- [ ] No repeat without variation; no immediate same-file repeats.
- [ ] No clicks at edges; tails fade.
- [ ] A small designed set: every weight-3 cue passes the "would they miss
      it?" test; no blip-per-keyframe, no unmotivated bed (02-spot §6).
- [ ] Music in conformed cues; downbeats on picture beats; stops at holds.
- [ ] `se.py validate` passes.

Sources: Murch, "Dense Clarity – Clear Density"; Overwatch GDC 2016
(Lawlor & Neumann); ITU-R BT.1359-1; game-audio variation practice. See
`research/craft.md`.
