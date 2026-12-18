> Read when: listing the moments of a piece — after Brief, before any sound is chosen.

# 02 · Spot — find, measure and weigh every moment

Output: `moments[]` in the cue sheet, each with a frame-accurate `t`, a
`kind`, a `weight`, and `what` in plain words. No sounds yet.

## 1. Passes (do them in this order)

1. **Feel pass** — play at speed, no stopping. Note the 2–5 moments you
   *remember* afterwards. Those are hero candidates.
2. **Detector pass** — run `scripts/se.py hits <video>`; it returns cuts and
   motion-energy peaks as candidate moments (`found_by: detector`, with
   `confidence`). Candidates, not answers (§5).
3. **Frame pass** — step through frame by frame around every candidate and
   every feel-pass note; measure `t` by the rules in §3.
4. **Story pass** — mark `beat`, `place` and `silence` moments: things no
   detector sees (a reveal, a punchline, a change of time, a held breath).
5. **Budget pass** — weigh (§4), then cut to the style's density (§6).

## 2. Moment kinds (contract enum) and what to look for

| Kind        | On screen                                  | Typical weight |
|-------------|--------------------------------------------|----------------|
| `cut`       | edit point, scene change                   | 3 (2 if it is a hard tonal shift) |
| `appear`    | element enters (pop, fade, scale-in, slide-in) | 2–3        |
| `disappear` | element leaves                             | 3              |
| `impact`    | contact: hit, land, slam, collide           | 1–2            |
| `mechanism` | one action of several contacts: reload, latch, ratchet run, machine cycle; `t` = the hero contact (seat, slam) | 1–2 |
| `move`      | travel, swipe, fly-by, camera whip          | 2–3            |
| `transform` | morph, unfold, assemble, colour/state change | 2             |
| `text`      | title, word, counter, type-on              | 2–3            |
| `ui`        | tap, toggle, hover, notification, success  | 2–3            |
| `beat`      | story turn, reveal, punchline, logo resolve | 1             |
| `rhythm`    | music beat the picture cuts to              | 3 (grid, not hits) |
| `place`     | new location, time jump, inside↔outside    | 2 (ambience change) |
| `speech`    | a line that must stay clear                 | — (a protection zone) |
| `silence`   | an intentional drop                         | 1–2            |

Mechanisms: frame-step the action and write every contact's time in `what`
("mag seat 1.20 s, slam 1.84 s"); the family file gives the sentence
(`references/families/`).

Durations: give `end` to `move`, `transform`, `place`, `mechanism`, `silence`, `speech`,
and to holds (a shot that lingers ≥ 1 s on one element).

## 3. Measure frame-accurately

Work in frames, store seconds: `t = frame / fps`, then snap:
`t = round(t × fps) / fps`. Read fps from the file (23.976, 25, 29.97, 30,
50, 59.94, 60 are all common). Inspect stills of `t ± 6 frames`
(`adapters/ffmpeg.md` has the frame-export command).

| Kind | `t` is the frame where… | Gotchas |
|------|--------------------------|---------|
| `impact` | **first frame of contact** — first frame the objects touch, or the first frame of deformation/squash if contact happens between frames. | Motion blur: use the frame the blur ends. Camera shake usually starts 1 frame *after* contact; do not sync to the shake. |
| `appear` | **first visible frame** (opacity > ~10 % or scale > ~10 %). | Ease-in pops: the eye locks on the first frame, not the overshoot peak. Add a second moment at the overshoot only for weight-1 elements. |
| `disappear` | last frame the element is fully present (for a "pop out") or the frame it starts leaving (for a "whoosh out"). | Fades: usually no sound. |
| `move` | **apex / fastest frame** (largest position change between frames) or **arrival** (frame it stops) — whichever the eye follows. Pass-bys: frame of closest approach. `end` = arrival. | Whip pans: fastest frame is mid-blur. |
| `transform` | the **settle frame** (new state complete); risers top there. Long morphs: also `t` at start. | |
| `text` | first visible frame of each word that matters; for type-on, the first and last character. Slams: landing frame. | Don't spot every letter; it becomes texture (one bed cue). |
| `ui` | the frame the **UI state changes** (button depresses, toggle flips) — not when the cursor arrives. | Screen recordings often lag the click by 1–3 frames; trust the visual state. |
| `cut` | first frame of the incoming shot. | Pre-laps belong to the next scene's `place` moment. |
| `beat` | the frame the audience *understands*: reveal frame, punchline end, logo lock. | For a punchline, the beat is the reaction shot, often 4–12 f after the line. |
| `rhythm` | the music beat; compute from BPM: `beat_s = 60 / BPM`. | Match picture cuts to within 1 frame; if they disagree by > 2 f, the picture wins. |
| `place` | first frame of the new place; `end` = last frame. | |
| `silence` | the frame the drop starts; `end` = the frame sound returns (usually the hero). | |

Holds: a shot held on one element ≥ 1 s with no motion is a *rest*. Mark it
only if it is a deliberate dramatic pause (`silence`, weight 2).

Precision rule: an impact or UI moment measured to ±1 frame is acceptable at
≤ 30 fps; at ≥ 50 fps measure to ±2 frames (both ≈ 33–40 ms).

## 4. Weigh

- **Weight 1 (hero)**: the 1–2 moments per scene (or per 10–15 s) the piece is
  *about*: the reveal, the biggest impact, the logo, the punchline. Test:
  "if this had no sound, would the piece feel broken?" Yes → hero.
- **Weight 2 (support)**: moments that carry information or rhythm: key UI
  actions, product features, scene changes with new places, secondary hits.
- **Weight 3 (texture)**: everything else that moves. Most get no sound.

Hierarchy check: heroes ≤ 10 % of moments; weight 3 ≥ 50 %. A list with more
heroes than that has no hero.

## 5. Turning detector candidates into judged moments

For each `se.py hits` candidate:

1. **Re-measure**: motion-energy peaks often land 1–2 frames *after* contact
   (deformation, shake) or mid-move. Re-find the true frame by §3.
2. **Classify**: cut → `cut` (or `place` if location changes). Motion peak →
   ask what moved: contact → `impact`; entry → `appear`; travel → `move`.
3. **Discard**: camera noise, compression flicker, lighting changes,
   particles, cuts inside a continuous sequence the eye ignores (match cuts),
   anything with `confidence < 0.3` you cannot see on stepping.
4. **Merge**: candidates < 3 frames apart are one moment (keep the earliest
   frame the eye locks on).
5. **Add** what detectors miss: story beats, punchlines, small UI clicks,
   moments of stillness, off-screen events implied by reactions.
6. Keep `found_by: detector` on kept candidates; set `confidence` to your
   own judgement after inspection (≥ 0.8 when stepped and confirmed).

## 6. Decide density — and what gets no sound

Start from the style's density dial (cues per 10 s at weights 1/2/3), then:

- Weight 1: always sound (silence counts as a sound — see 03-treat `silence`).
- Weight 2: sound unless it collides with a hero or speech (§7).
- Weight 3: sound only up to the style's budget; group the rest into a
  bed/texture cue or leave them.
- **Never** spot two weight-1 moments < 1 s apart; demote one.
- **Fast montage** (cuts < 12 frames apart): do not hit every cut; hit every
  2nd or 4th on the music grid, or carry them with one whoosh/riser.
- **Repeated identical motions** (a list of 6 bullets popping in): sound all
  or every other; vary each (05-build §5). More than ~6 identical sounds in
  3 s reads as a machine gun — switch to one designed group sound.

### Anti-pattern: "every keyframe gets a blip" (reads as AI-sloppy)

A UI blip on every keyframe, label or element entry, over a constant synth
bed, was judged "AI sloppy" by a real client. **Density follows story
weight, not animation events.** Tests before you keep a weight-3 sound:

- Does it mark something the *story* needs (an action, a change, a result)?
  An element merely animating in is not enough.
- Would a viewer miss it if it were gone? If not, delete it.
- Is there a continuous bed under everything? Remove it unless the style
  requires one; a bed with no arc is wallpaper.
- Target: a **small designed set** of sounds at exact, measured times — real
  clicks and keys for UI, impacts timed from the motion — not one sound per
  event the detector found.

## 7. Protection and collision zones

- `speech` moments: no weight-2/3 transients inside words; hero hits only in
  gaps ≥ 300 ms. Mark gaps while spotting.
- Two moments ≤ 4 frames apart: they will smear into one perceptual event
  (≈ 100–150 ms). Pick the one the eye follows; the other gets no transient
  (body or tail only).
- Before each weight-1 moment, check the 0.25–1 s before it: candidates
  there fight the hero. Remove them, or mark a `silence` moment.

## 8. Write it

```json
{ "id": "m07", "t": 12.433, "kind": "impact", "weight": 1,
  "what": "phone lands on table, logo flashes", "found_by": "detector",
  "confidence": 0.9 }
```

Ids never renumber; new moments take the next free id (`m14`, `m07b`).
Order `moments[]` by `t`.

Sources: Chion, *Audio-Vision* (synchresis); ITU-R BT.1359-1; Thom,
*Designing a Movie for Sound*; practice notes in `research/craft.md`.
