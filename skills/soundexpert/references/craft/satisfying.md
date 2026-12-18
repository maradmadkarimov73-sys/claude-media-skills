> Read when: scoring any action, motion graphic, cut, hit series or particle flow, or when a mix is called sparse, sloppy, musical, repetitive or annoying.

# What makes motion sound satisfying

Professional "satisfying" sound, like a gun reload, a premium UI or a product film, is not one good sample
per event. It comes from **every** motion having a sound, many quiet layers, a clean level ladder and silence
placed with intent. The usual failure is a beautiful picture with sparse spotting and melodic "do-re-mi" cues,
which listeners read as lazy AI sound design.

## 1. Cover every move, not just every hit

Hits are the obvious 20 percent. The satisfaction lives in the other 80 percent: the moves between hits.

- List each move of the hero object from its keyframes. That covers launch, wind-up/coil, dash, contact, hold,
  exit/skid, glide, approach, seat and sink. Each move gets its own sound.
- Fit each whoosh to its move. Resample it so its audible body lasts as long as the move. A faster, shorter move
  then sounds shorter and brighter, which is physically right. Put the loudest point on the move's speed peak,
  read from the easing: `ease-in` peaks at the end, `ease-out` near the start, `ease-in-out` in the middle.
  Pan it along the path.
- Particles, energy and debris that travel get a **flight** sound per particle, a short filtered air whose
  density follows the picture, and an **arrival** where they land, such as a drip, tick or tiny seat. A stream
  that is heard grain by grain is alive. One long noise sweep is not.
- Each camera zoom gets air scaled by **speed × amount**. A tiny fast punch-in gets a 70 ms tight puff under the
  hit. A big fast push or whip gets a full whoosh. A slow small drift gets a barely audible cloth air or nothing.

## 2. Layer like a reload: body, weight and edge

A reload is grip, slide, metal catch, spring and seat: five sounds that read as one action. Build heroes the same way.

| Layer | Job | Typical treatment |
|---|---|---|
| Body | the main air or contact | main level, mid band |
| Weight | makes it heavy, felt on a phone | −8 to −10 dB, low-passed ~450 Hz |
| Edge | the crisp detail that sells sharpness | −10 to −12 dB, high-passed ~3 kHz |
| Pre (reverse) | a reversed swell that sucks into the contact and ends exactly on it | −10 dB, ends on the frame, 3 ms fade |
| Tail/settle | drip, rattle, tick, exhale after the event | short, quieter, cut before the next contact |

Keep each layer short and give it its own job. If two layers do the same job, delete one.

## 3. Reverse and processing are tools, not tricks

- **Reverse swells** (a soft whoosh reversed, ending on the contact) make hits feel inevitable. Use them on the
  heaviest contacts and state changes, never on every tick.
- **Process the SFX themselves**: EQ each layer into its band, pitch by small random amounts per repeat, use
  time-fit resampling, a short room only where the space is visible, and low-pass anything bright. In an editor,
  use each clip's own gain, fades, speed/pitch and audio effects. Keep each cue an editable clip.
- Filters tame a harsh sample. They cannot fix a badly chosen one, so swap the source.

## 4. Silence is a sound

Find silence from the **story**, not the timeline:

- **Slow motion / bullet time**: the world drops out. Remove beds and ambience and keep only the hero's slowed air.
- **Hit-stop / impact frame / black frame**: an empty frame of audio after the contact is louder than any boom.
- **Stuck or held states** (a blade stuck in, a held breath): let 100–200 ms of nothing hold the tension.
- **Realisation / decision beats**: thin the bed before the turn so the turn is heard.
- Never place silence where the picture is busy and nobody is holding their breath. That reads as missing sound.

## 5. Never melodic, never repetitive

- SFX are physical. No note ladders on counters, no rising scale on repeats, no arpeggio on returns, no chord on
  hits, no pad "bloom" on a UI state. Pitch something only if the picture shows a thing that sounds a pitch.
- Avoid repetition by **varying the take, pressure, length and layer count**, plus a small *random* detune
  (±1–2 semitones) and ±1–2 dB. Never vary it as a run.
- Each hit in a series is a **different action**: slash, double snip, stab-hold-split, glance and skitter, slow
  clean slice. Give each its own contact material and its own after-sound.
- **Flow** comes from the scene's dramatic arc: density and level follow the action. Draining thickens, a
  decision thins it out, the cuts escalate, the finale goes quiet and then resolves, and the return is the
  reward. Write that arc down before you pick sounds.

## 6. Satisfying finales resolve, they do not explode

A slow-motion or hero finale ends on a **clean, readable, satisfying contact**: one perfect slice, a seat or a
soft release, followed by silence or a slow exhale. Booms, blasts, rumbles and shockwave thumps are what people
call "AI sound design". Drop them unless the picture is literally an explosion and the user wants one.

## 7. Level ladder and the listening check

Foreground contacts sit about 6–10 dB above moves, moves 6–10 dB above particles and beds, and beds are nearly
subliminal. Measure each lane's loudness separately and check the ladder. Then check that a constant texture
(fizz, hiss, gear) is not filling the gaps. That texture is the "noisy, annoying" complaint, every time.

## 8. A cut must sound like a cut, not a whoosh

The motion air must never own the contact frame. Peak the dash whoosh about 30–50 ms before contact and keep it
3 dB under the contact. The contact itself is a stack of **edge** (a bright, short swish, high-passed), **body**
(the material actually parting: flesh, fruit, rope or tube) and a short **after** (a split, spray or drips, a few
falling pieces). A series escalates: small splits on the early cuts, and the finale gets the full **slice →
ringing freeze → splash → pieces fly home**. That is the sword-game anatomy. Measure each lane: finale > cuts >
moves > particles > beds.

## 9. Generating the layers

Generate **one physical event per prompt** (edge, body, ring, split, splash, return as separate takes) and stack
them yourself. Name the source, material and action, a close dry mic, an instant attack, a short tail and
explicit exclusions. Mood words ("epic", "satisfying whoosh") return noisy trailer sound. Recipes and a worked
sword-cut set: `sources/generators/elevenlabs.md`, section "Layered contacts".
