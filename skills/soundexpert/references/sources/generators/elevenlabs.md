> Read when: generating a sound effect (or a short music element) with ElevenLabs — `tool: "elevenlabs-sfx"` or `"elevenlabs-music"`.

# ElevenLabs Sound Effects (checked December 2026)

- **Good at:** one-shots of every role, realistic foley, impacts, whooshes, UI, creature
  and vocal-ish sounds, short ambiences, musical one-shots (drum loops, stabs). v3 follows
  multi-part prompts ("X, then Y") and vocal/musical content better than v2.
- **Bad at:** exact counts ("4 knocks" often ignored), precise rhythm, long evolving beds
  (> 30 s), consistent "same sound, slight variation" series (use seeds/variations + pitch
  instead), very low sub content (add a procedural sub layer).
- **Max length:** 30 s (`duration_seconds` 0.5–30). Omit it and the model picks a length.
- **Loop:** `loop: true` makes a seamlessly looping file — use for ambiences/drones.
- **Cost:** 40 credits per second when `duration_seconds` is set. Commercial use needs a
  paid plan; WAV/PCM at 44.1 kHz+ needs Pro tier or above (lower tiers: MP3).
- **Licence:** paid plan → commercial use (`terms: "generated"`, `attribution: ""`).
  Free plan → non-commercial only, must credit "elevenlabs.io" → `personal` projects only.
  Sources: ElevenLabs help centre "Can I publish the content I generate" (see research).
- Models: `eleven_text_to_sound_v3` (use this), `eleven_text_to_sound_v2` (default in the
  API until it is removed on 2027-03-01 — always pass `model_id`).

## API call

```bash
curl -s -X POST "https://api.elevenlabs.io/v1/sound-generation?output_format=wav_48000" \
  -H "xi-api-key: $ELEVENLABS_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "text": "Heavy steel door slamming shut in a concrete corridor, single hit, short metallic ring, close-up",
    "model_id": "eleven_text_to_sound_v3",
    "duration_seconds": 2.0,
    "prompt_influence": 0.5,
    "loop": false
  }' -o c12_take1.wav
```

- `output_format` (query): `wav_48000` / `pcm_48000` (Pro+), `mp3_44100_128` (default),
  `mp3_44100_192` (Creator+), `opus_48000_*`.
- `prompt_influence` 0–1, default 0.3. Use **0.5–0.7** for specific SFX (more literal),
  **0.2–0.3** for design/texture (more variation between takes).
- No `seed` parameter: variation comes from re-running. Store the request-id response
  header (if present) or the take number in `cue.query.generate.seed`.
- Python SDK: `client.text_to_sound_effects.convert(text=..., duration_seconds=..., prompt_influence=..., loop=..., model_id=...)`.
- Also exposed on fal, Replicate, ComfyUI and other gateways (same params, different keys).

## Prompt recipe

Shape: **source + action + material/surface → character → space/perspective → format**.
v3 wants *action, setting, atmosphere, performance* — describe the scene, not a category.
Use library words the model learned: `one-shot`, `impact`, `whoosh`, `braam`, `riser`,
`stinger`, `ambience`, `loop`, `drone`, `glitch`, `foley`, `close-up`.

### By role (patterns built from the vendor prompting guide; audition every take — durations are `duration_seconds`)

| Role | Prompt | s |
|---|---|---|
| impact (real) | `Wooden crate dropped onto a concrete floor, single heavy impact, splintery crack, short room reflection, close-up` | 1.5 |
| impact (cinematic) | `Massive cinematic impact, deep sub boom with metallic crash on top, long dark reverb tail, trailer hit, one-shot` | 4 |
| impact (cartoon) | `Cartoon bonk on the head, hollow wooden knock with a springy boing after it, comedic` | 1.2 |
| whoosh | `Fast whoosh passing close by from left to right, airy and bright, quick Doppler, clean, isolated` | 1.2 |
| whoosh (heavy) | `Large heavy object swinging past the camera, deep low whoosh, rumbling air, cinematic` | 1.8 |
| whoosh (transition) | `Short swoosh transition for a video cut, smooth air sweep with a soft tail, modern` | 1 |
| ui click | `Soft plastic UI click, short subtle tick, clean mobile app button tap, isolated one-shot` | 0.5 |
| ui confirm | `Soft rubber button pressed and seated firmly, a small warm click with a tiny cushioned thump, close, dry, no tones` | 0.6 |
| ui error | `A plastic switch that will not engage, a short dull double knock, muted, close, dry, no tones` | 0.6 |
| ui data / text-on | `Fast digital data chatter, tiny computer blips and ticks, text appearing on screen, clean` | 1.5 |
| foley (hands) | `Close-up foley of hands picking up a set of keys from a wooden table, jingling, dry studio` | 2 |
| foley (cloth) | `Leather jacket movement, a person turning quickly, creaking leather and cloth rustle, close-up, dry` | 2 |
| foley (steps) | `Footsteps of a woman in heels walking slowly on a marble floor in an empty hall, five steps` | 5 |
| ambience | `Quiet city apartment at night, distant traffic hum, occasional far car pass, faint fridge buzz, no voices` + `loop: true` | 20 |
| ambience (nature) | `Forest at dawn, gentle wind in leaves, sparse birdsong, a distant stream, calm` + `loop: true` | 20 |
| riser | `Tension riser building over six seconds, rising synth and noise, accelerating pulse, ends abruptly at its peak` | 6 |
| stinger | `Short cinematic horror stinger, dissonant string screech with a deep hit, ringing tail` | 3 |
| braam | `Spacious braam suitable for high-impact movie trailer moments` (ElevenLabs' own example) | 4 |
| design / magic | `Soft airy shimmer rising, tiny glassy sparkles like fine sand on glass, gentle whoosh, no melody, no chimes` | 2 |
| sequence (v3) | `Sword drawn from a metal scabbard, then clashing hard against another blade` | 3 |

### Layered contacts: clean, satisfying, never annoying

Write each prompt like an editor's brief to a foley recordist:
`[one source] [material] [action], [mic distance], [room], [attack], [length/tail], [exclusions]`.
One event per prompt. Stack the layers yourself. Ask for 0.5–1.0 s and trim. Use `prompt_influence` 0.6.
Generate 3–4 takes per layer, keep the one with the cleanest transient and the shortest tail, and bank it.
Never ask for tones, chimes or notes on an SFX. Sound effects are physical (`craft/satisfying.md`).

A worked set for a slow-motion sword cut through a liquid-filled tube:

| Layer | Prompt | s |
|---|---|---|
| edge | `A single thin katana blade swishing past very close, crisp high air, instant, very short, dry, no impact, no ring, no room` | 0.5 |
| body | `A sharp knife slicing cleanly through a juicy ripe watermelon in one stroke, close mic, dry, wet crisp flesh tearing, no impact, short tail` | 0.8 |
| ring | `A polished steel blade lightly resonating after a cut, faint metallic shimmer, close, dry, fades quickly, no hit` | 0.8 |
| split | `A thin plastic drinking straw full of juice cut in half, a small wet pop and short spray, close, dry` | 0.6 |
| splash | `Juice splashing and spraying outward from a cut fruit, many small droplets landing softly, close, dry, no impact` | 1 |
| return | `Small water droplets dripping quickly into a glass that is already half full, soft, close, dry, no room` | 1 |

### Style append

cinematic `epic, huge low end, wide stereo, long reverb tail` · cartoon `cartoon, exaggerated,
bouncy, comedic` · corporate `clean, modern, minimal, subtle` · retro `8-bit, chiptune,
retro arcade` · horror `unsettling, dissonant, dark` · lo-fi `warm, muffled, vinyl texture`.

### Fixes by reject reason

| Problem | Change |
|---|---|
| music appears | add `sound effect, isolated, no music`; lower nothing else |
| too long / tail cut | set `duration_seconds` 0.5–1 s longer, fade in Build |
| too reverberant | `dry, close-up, studio recording` |
| too small | name a bigger source and add `heavy, deep, massive` |
| several hits | `single hit, one-shot`, shorten duration |
| generic | add surface/material and setting (v3 rewards scenes) |
| verb ignored | prefer precise verbs ("arguing" beat "fighting" in ElevenLabs' tests) |

## Music (`tool: "elevenlabs-music"`)

Eleven Music API (paid plans, commercial use under the Eleven Music terms) for beds,
logos and stingers with structure: describe genre, tempo (BPM), key, instruments, mood,
structure ("8-bar intro, build, hit at 0:15, outro"), and "instrumental". Keep the
generated stem names and the prompt in the cue. For drum loops or single stabs, the SFX
endpoint with `"90s hip-hop drum loop, 90 BPM"`-style prompts is cheaper.
