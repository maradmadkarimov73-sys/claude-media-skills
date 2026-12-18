> Read when: a cue has a treatment and needs an actual audio file — deciding find vs generate vs synthesise vs record, searching, auditioning, picking, and logging the licence.

# 04 · Source

Input: cues with `role`, `intent`, `treatment`, `status: planned`.
Output: each cue gets `file`, `query`, `license`, `sync_point_s` (rough; Build refines), `status: sourced`.

## 1. Decide the path (per cue, in this order)

| Ask | If yes → |
|---|---|
| Does the user's own library / project folder already have it? | **Reuse** (`organising.md`). Fastest, licence already known. |
| Is it a simple tonal/noise shape (UI blip, beep, sine riser, sub drop, room-tone bed, glitch)? | **Synthesise** locally (`generators/procedural.md`). Zero licence risk, exact length, perfect sync point. |
| Is it a mechanism, machine, tool, handled gun, bounce, whoosh, wind or UI control/gesture on stylised picture, or a layer under a recording? | **Model** it: `scripts/se.py synth <recipe>` (`families/README.md`). Physics-true rates and decays, every contact time in `marks`, round-robin with `--variations`. |
| Is it a real-world physical sound the audience knows (door, glass, footstep on gravel, rain, car pass-by, crowd)? | **Find** in a library. Recorded reality beats generation for believability. |
| Must it follow on-screen motion frame-by-frame over seconds (a whole action sequence, a body moving through foley)? | **Video-to-audio** (`generators/README.md`, video-to-audio rows), then replace the hero hits with found/designed ones. |
| Is it stylised, impossible, or hyper-specific ("crystalline magic shimmer that turns into a low growl", "cartoon spring wobble, rubbery")? | **Generate** text-to-audio (`generators/README.md`). |
| Is it music (bed, sting, logo)? | Find in a music library with a Content-ID clearance path, or generate with a music model (`generators/README.md` music rows). |
| Is it a voice reaction, a unique prop the user owns, or anything a library and generator both miss after 2 rounds? | **Record** (phone is fine: 48 kHz WAV, 15–30 cm from source, quiet room, 5 takes, clap on take 1). |

Hero cues (`weight: 1`) get two paths in parallel (e.g. find + generate), then the better one wins. Texture cues take the first acceptable result.

## 2. The search loop

```
query → fetch 10–20 → shortlist by metadata → audition 3–6 → reject with reason → refine → pick
```

1. **Build the query** from the cue (vocabulary: `sources/search-vocabulary.md`):
   `[UCS CatID or category] + [source object] + [material] + [action] + [character] + [perspective]`.
   Example cue "laptop lid snaps shut, hero": `MECHLtch laptop plastic close snap close-up`.
   Write it into `cue.query.ucs` and `cue.query.keywords`; put known bad matches in `cue.query.avoid`.
2. **Fetch 10–20 hits.** Filter in the request, not afterwards: licence (CC0 / no-attribution first), duration window (see table), WAV, ≥44.1 kHz.
3. **Shortlist on metadata** (no listening yet): reject wrong licence, wrong length, mono/stereo mismatch for a bed, titles with "music", "loop" when you need a one-shot, user rating < 3.5 when ratings exist.
4. **Audition 3–6** (previews are fine for judging; download the original for use). For each, check in this order; the first failure is the reject reason:
   - `wrong-object` — it is not the thing (a door that sounds like a drawer).
   - `wrong-size` — scale mismatch (small object, big boom).
   - `wrong-perspective` — distant when the shot is close, or the reverse.
   - `wrong-space` — baked-in reverb that does not match the location.
   - `wrong-length` — the event is longer/shorter than the action; trimming would cut the tail.
   - `dirty` — noise floor, hum, clipping, other events in the file, mouth noise.
   - `too-familiar` — a stock sound every viewer knows (the Wilhelm-class cliché) unless the style asks for it.
   - `style-clash` — realistic in a cartoon, cartoonish in a drama.
5. **Refine by the reject reason**, not by random synonyms:
   wrong-object → change the noun or the UCS CatID · wrong-size → add `small`/`heavy`/`large` · wrong-perspective → add `close-up`/`distant`/`interior` · wrong-space → add `dry`, avoid `reverb`/`hall` · dirty → sort by rating, add `clean`, `studio` · too-familiar → drop the common noun, search by material + action (`cardboard crumple fast` instead of `paper`).
6. **Stop rules.** Hero: pick after ≤ 3 refinement rounds or 12 auditions, else switch path (generate/record). Support: ≤ 2 rounds. Texture: first acceptable. Never loop forever on one cue.

### Duration windows for filtering

| Role | File length to search |
|---|---|
| ui | 0.03–0.5 s |
| impact / hard-fx one-shot | 0.2–3 s (tail included) |
| whoosh | 0.3–2.5 s |
| foley one-shot | 0.1–2 s; foley pass/walk 3–30 s |
| riser | ≥ the build length on screen (2–12 s) |
| stinger | 1–6 s |
| ambience | ≥ 30 s, ideally ≥ 60 s (loops audibly below 20 s) |
| music bed | ≥ scene length, or a loopable track |

## 3. How to pick

Score each shortlisted candidate 0–2 on five axes, pick the highest total, ties → the cleaner file:

| Axis | 2 = | 0 = |
|---|---|---|
| Fit | it *is* the object/action | a stand-in |
| Sync | one clear transient where the eye locks | smeared or multiple onsets |
| Character | matches the style and treatment intent | generic or clashing |
| Quality | clean, ≥ 44.1 kHz, no clipping, no baked reverb unless wanted | noisy or lossy |
| Licence | CC0 / generated with commercial rights / paid licence held | attribution-required or unclear (→ 0 = reject if unclear) |

Keep the runner-up in `cue.note` (`alt: <source>:<id>`) — repeats need variations (pitch ±1–3 st, alternate file) and the user may reject the first pick.

For layered designs (Build stage), source by layer: transient (short, bright, 0.01–0.1 s), body (the weight, 0.2–1 s), tail (reverb/debris, 1–4 s), sweetener (character). Each layer is its own cue in one `group` and its own search.

## 4. Generating instead

1. Open `generators/README.md`, pick the tool by role + licence need.
2. Write the prompt by that tool's recipe; fill `cue.query.generate = {tool, prompt, duration_s, seed}`.
3. Generate 3–4 variants (seeds/takes) per hero, 2 per support. Audition with the same reject reasons.
4. Generated files are usually too long and too loud at the head: trim silence, fade the tail, find the transient with `scripts/se.py onsets`.
5. Keep the exact prompt and seed — the cue must be regenerable.

## 5. Record the licence into the cue (always, before `status: sourced`)

```json
"license": {
  "source": "<library-id>",            // library or generator id from sources/libraries.md or generators/, or procedural | recorded | user-library
  "id": "<item id>",                        // library item id, or generator request id / seed
  "terms": "CC0",                      // CC0 | CC-BY-4.0 | CC-BY-NC-4.0 | royalty-free | subscription | generated | generated-NC | own-recording
  "attribution": ""                    // exact credit line if required, else ""
}
```

Rules (details: `sources/licensing.md`):
- `terms` unclear → do not use the file. Mark `status: rejected`, `note: "licence unknown"`.
- NC (non-commercial) files only if the brief says personal/non-commercial and no monetisation. Default is commercial.
- CC-BY: write the exact credit now (`"<title>" by <author> (<url>) CC BY 4.0`); the delivery step collects all `attribution` strings into the credits.
- Generated: `terms: "generated"`, `attribution` per the tool's plan (some free tiers demand credit), and put the model + plan in `cue.note` (`<tool> <model version>, <plan>`).
- Subscription libraries: note the account/plan and the project/channel it was licensed for.

## 6. File hygiene on download

- Save as `<cueId>_<UCS-style name>.wav`, e.g. `c12_DOORWood_Heavy Oak Slam_<Source>.wav` (convention: `sources/organising.md`).
- Convert to 48 kHz / 24-bit WAV for video, keep the original next to it if lossy.
- Mono for point sources (impacts, foley, UI); stereo for beds, whooshes that pan, music.
- Set `file` to a project-relative path.

## Done when

Every non-silent cue has `file`, `license.terms`, a recorded `query` (keywords or generate prompt), a rough `sync_point_s`, and `status: sourced`; every reject is a `status: rejected` cue with a reason in `note`, not silently dropped.
