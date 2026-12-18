> Read when: a cue should be generated rather than found — choosing the tool, and the prompt grammar shared by every text-to-audio model.

# Generators (checked December 2026)

Prices and limits move monthly; the per-tool file says where to re-check.
`tool` = the id to put in `cue.query.generate.tool`; file = `<tool>.md`
(`elevenlabs-sfx` and `elevenlabs-music` share `elevenlabs.md`).

| tool | Kind | Best for | Max length | Loop | Cost (approx.) | Output licence |
|---|---|---|---|---|---|---|
| `procedural` | ffmpeg synthesis | UI, beeps, risers, sub booms, noise whooshes, glitches, beds | unlimited | yes | free | yours, no credit |
| `elevenlabs-sfx` | text → SFX (API) | **default for one-shot SFX of any role**; impacts, whooshes, foley, stingers, short ambiences | 30 s | yes (`loop: true`) | 40 credits/s (paid plans from ~$5/mo) | paid plan: commercial; free: non-commercial + credit |
| `stable-audio` | text → audio (API + open weights) | textures, drones, risers, ambience beds, music-like design, long files | API 3.0: 380 s · 2.5: 190 s · open 3.0 Small/SFX: ~2 min | via crossfade | API $0.08/generation; open weights free | API: commercial; open weights: Stability Community License (free < $1M revenue) |
| `audiocraft` | open-source AudioGen / MusicGen (local) | offline experiments, research, drafts | ~10–30 s | via crossfade | free (GPU) | weights **CC BY-NC 4.0** → personal only |
| `mmaudio` | video → audio (open, local/hosted) | foley and hard-fx synced to a clip, first pass of a whole action shot | 8 s default (longer degrades) | no | free / pay-per-run hosts | code MIT, checkpoints **CC BY-NC 4.0** → personal, or timing guide |
| `hunyuanvideo-foley` | video → audio (open weights) | higher-fidelity 48 kHz foley to picture | ~10 s clips | no | free (8–20 GB GPU) | weights CC BY-NC 4.0 / Hunyuan Community Licence (excludes EU, UK, KR) → personal |
| `mirelo` | video → audio (API) | whole edits: SFX + foley + ambience timed to cuts, up to 10 min (SFX 2.0) | 600 s | no | $0.015/s per sample (fal) | fal lists it for commercial use |
| `adobe-firefly` | text/voice → SFX (Firefly app, Premiere) | commercially "safe" SFX for client work; voice-timed SFX | 30 s, 4 variations | no | Firefly generative credits | commercial, trained on licensed data |
| `elevenlabs-music` | text → music (API) | beds, stingers, logos with structure | minutes | no | paid plans | paid plan: commercial |
| `lyria` | text/image → music (Google Vertex / Gemini API) | instrumental beds, songs, logos; prompt-timed structure | 30 s clip · 184 s Pro · ~2 min 3.5 | no | per request | commercial per Google terms; SynthID watermark |
| `suno` | text → song/instrumental (app) | full songs, instrumentals with vocals/genre | minutes | no | subscription | paid plan: commercial; free: non-commercial; no official public API |

Not recommended now: **Udio** (after the 2025 label deals it is a walled garden — no
download/export for most users); video models' native audio (**Veo 3.x, Kling, Sora**) —
fine for previews, but you cannot separate or re-time the sounds, so source per cue
instead.

## Choose

1. Real-world, recognisable → find first (`../libraries.md`); generate only if the search fails.
2. Simple synthetic shape → `procedural`.
3. One-shot SFX, any role → `elevenlabs-sfx` (v3 model) → `stable-audio` if it fails.
4. Long texture/drone/ambience bed → `stable-audio` (or `elevenlabs-sfx` loop + crossfade).
5. Foley that must track motion over several seconds → `mirelo` (whole edit) or
   `mmaudio` / `hunyuanvideo-foley` (short clip, local; non-commercial weights → personal
   work, or keep only their timing for commercial work), then replace the hero hits.
6. Client says "no unlicensed AI training data" → `adobe-firefly` or `stable-audio`
   (both state licensed training data) or `procedural`.
7. Music → library first (Content-ID path), then `elevenlabs-music` / `lyria` / `suno`.

## Prompt grammar (all text-to-audio SFX models)

```
[count + source] [action] [material/surface] , [character adjectives] , [space/perspective] , [recording/format words]
```

- One event per prompt for one-shots. Sequences only when you need them, joined by "then".
- Concrete nouns beat genre words: "steel pipe dropped on concrete" > "metal impact".
- 2–4 character words, ordered by importance: size → texture → brightness → speed.
- State space and distance: "close-up, dry studio" / "distant, large hall" / "outdoors".
- Add format words models learned from library metadata: "one-shot", "single hit",
  "isolated", "sound effect", "no music", "loopable".
- Ask for the tail you want: "short decay" / "long reverb tail".
- Length: set the duration parameter instead of writing it in the prompt; one-shots 1–3 s,
  whooshes 1–2 s, risers = on-screen build + 0.5 s.

### Per role (start here, then add the cue's specifics)

| Role | Pattern |
|---|---|
| impact | `Heavy [object] slamming onto [surface], single hit, deep low-end thump, short [room] tail, cinematic, one-shot` |
| whoosh | `Fast [size] whoosh passing close by left to right, airy [texture], quick Doppler, clean, isolated` |
| ui | `Soft [material] UI click, short tick, subtle, clean, mobile app button, isolated, one-shot` |
| ambience | `[Place] ambience at [time], [3 layered elements], steady, no voices in foreground, loopable` |
| foley | `Close-up foley of [hand/feet action] on [material], [manner], dry studio recording` |
| riser | `Tension riser building over [N] seconds, rising pitch, [texture: strings/synth/noise], ends abruptly at its peak` |
| stinger | `Short cinematic stinger, [braam/orchestral hit/synth stab], [emotion], ringing tail` |
| design | `[Abstract source] morphing into [other source], [texture], [motion], otherworldly` |

### Per style (append)

| Style | Add |
|---|---|
| cinematic / trailer | `epic, huge low end, punchy, wide stereo, big reverb tail` |
| cartoon / kids | `cartoon, comedic, exaggerated, bouncy, rubbery, playful` |
| corporate / tech | `clean, modern, minimal, polished, subtle, digital` |
| realistic / doc | `natural, realistic, field recording, unprocessed` |
| retro / game | `8-bit, chiptune, retro arcade, lo-fi` |
| horror | `unsettling, dissonant, metallic scrape, dark, distant` |
| lo-fi / cozy | `warm, soft, muffled, vinyl texture, gentle` |
| sci-fi | `futuristic, synthetic, energy, servo, electronic hum` |

## After generating (every tool)

1. Generate 3–4 takes for heroes (different seeds), 2 for support.
2. Trim leading silence; find the transient (`scripts/se.py onsets`) → `sync_point_s`.
3. Fade out the last 10–50 ms; peak-normalise to −1 dBFS before Level.
4. Record `query.generate = {tool, prompt, duration_s, seed}` and `license` (tool's plan).
5. Reject reasons are the same as for found sounds (`../../method/04-source.md`).
