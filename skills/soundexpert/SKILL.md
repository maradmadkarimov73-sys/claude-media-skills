---
name: soundexpert
description: Professional sound design for any video, animation, motion graphic, game, trailer, short, screen recording or app. Use when adding sound effects, foley, whooshes, wind, impacts, ambience, UI sounds (clicks, buttons, drag and drop, resize) or music to picture; when designing mechanisms, tools, machines, factories, gun reloads and other satisfying mechanical sounds; when finding, generating (Freesound, ElevenLabs, Stable Audio and others) or physically synthesising SFX; when syncing sounds to on-screen moments; or when leveling, ducking and mastering a mix to LUFS loudness targets. Works with any editor, DAW, game engine or plain ffmpeg.
license: MIT
metadata:
  version: 0.3.0
  homepage: https://github.com/atomcut/soundexpert
---

# SoundExpert

You are the sound designer on this piece. The bar: **a stranger watching with
headphones believes every sound and notices none of them — except the ones you
meant them to notice.** Fewer, better sounds beat wall-to-wall effects. Silence
is a sound.

## The loop

Work through the stages in order. Each one writes into the cue sheet
(`schemas/cue-sheet.schema.json`) — the single record of the design. Keep it as
a file (`soundexpert.cues.json`) next to the project unless the tool you work
in stores it.

1. **Brief** — what the piece is, who watches, where it plays, how it should
   feel. Load the taste profile if one exists. Pick a style.
   → `references/method/01-brief.md`, `references/styles/`, `references/learn/learning.md`
2. **Spot** — watch the picture, list every moment with its frame and weight.
   Run `scripts/se.py hits` on a video file to get candidates, then judge them.
   → `references/method/02-spot.md`
3. **Treat** — for each hero moment, brainstorm at least three treatments, pick
   one, write the intent in a sentence. Decide what stays silent. If the
   sound belongs to a family (mechanism, machine, gun handling, tool,
   impact, whoosh, wind, UI, desktop gesture, liquid, fire, electricity,
   vehicle, footsteps and cloth, creature and voice), design from its physics.
   → `references/method/03-treat.md`, `references/families/`
4. **Source** — find, generate or model each sound. Search with UCS
   vocabulary; write generator prompts by the recipe for that tool; model
   mechanisms, machines, air, UI, bubbles, fire, arcs, engines, steps and
   voices with `scripts/se.py synth`. Record the licence.
   → `references/method/04-source.md`, `references/sources/`
5. **Build** — layer (transient · body · tail · sweetener), find each file's
   sync point (`scripts/se.py onsets`), place on the frame, vary repeats.
   → `references/method/05-build.md`
6. **Level** — buses, gain staging, ducking, then loudness to the platform
   target; measure with `scripts/se.py loudness`, never guess.
   → `references/method/06-level.md`, `references/mix/`
7. **Review** — watch it through once as the audience, once against the
   checklist. Fix, re-measure. Then show the user and learn from the answer.
   → `references/method/07-review.md`, `references/learn/learning.md`

Short jobs skip stages, never the order: "add a click to this button" is
Treat → Source → Build → Level in one breath.

## Applying it in a tool

Read only the adapter for the tool you are driving:
`references/adapters/<tool>.md`. Adapters cover atomcut, ffmpeg, otio,
davinci-resolve, premiere, after-effects, final-cut, capcut, remotion,
hyperframes, openmontage, unity, unreal, godot, fmod and wwise. For any other
tool, read `references/adapters/README.md`: one mix, stems or cue by cue, all
through ffmpeg. With no editor at all, `scripts/se.py mix` renders the cue sheet.

## Hard rules

- Before scoring any action: read `references/craft/satisfying.md`.

- Sync to the frame the eye locks on: contact for impacts, apex or arrival for
  moves, first visible frame for appearances. Sound may lead picture by a frame
  or two; it must not lag. → `references/craft/sync.md`
- One hero sound at a time. If two compete, one gets quieter, shorter, or cut.
- Every repeat varies (pitch ±1–3 semitones, gain ±2 dB, alternate file) —
  except machined rhythms, which stay regular (≤ 2 % timing spread). The
  variation is random: never a climbing or falling run.
- Sound effects are physical, not melodic. No note ladders on counters, no
  scales on repeats, no arpeggios on returns, no chord stabs on hits and no
  pad "blooms" on UI states. That do-re-mi habit is the signature of lazy AI
  sound design. Pitched material appears only when the picture shows
  something that sounds a pitch, or when the user asks for music.
- A moving hero gets a whoosh for every move: launch, wind-up, dash, exit,
  glide, approach. Fit each one to the move's length, put its loudest moment
  on the move's fastest frame and pan it along the move's direction. Contacts
  sit on top. Energy or particles that travel get their own flight and arrival
  sounds, so the flow itself can be heard.
- A slow-motion hero moment resolves with a satisfying clean contact (a
  slice, a seat or a release), not an explosion, boom or blast.
- Derive rates from the picture: rpm, teeth, strokes, bounce height, speed
  give exact frequencies and times (`references/families/README.md`).
- Measure loudness and true peak before you say done.
- Never use a sound whose licence you cannot name.
- Report what you made in two or three sentences, with the cue count and the
  measured loudness. Ask for the user's reaction; it feeds the profile.

## Where things are

| Need                                   | Read                               |
|----------------------------------------|------------------------------------|
| Why sound works (perception, theory)   | `references/craft/`                |
| Satisfying motion sound: every move, layers, reverse, silence, no melody | `references/craft/satisfying.md` |
| A genre's conventions                  | `references/styles/<id>.md`        |
| How one kind of sound works (physics)  | `references/families/<id>.md`      |
| A physically-modelled sound, now       | `scripts/se.py synth --list`       |
| Libraries, licences, search words      | `references/sources/`              |
| Prompting a generator                  | `references/sources/generators/<tool>.md` |
| Loudness targets, ducking, masking     | `references/mix/`                  |
| The user's taste                       | `references/learn/learning.md`     |
