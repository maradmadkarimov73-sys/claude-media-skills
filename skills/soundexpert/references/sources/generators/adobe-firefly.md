> Read when: the user works in Adobe (Firefly web, Premiere) or a client requires "commercially safe" AI audio — `tool: "adobe-firefly"`.

# Adobe Firefly Generate Sound Effects (checked December 2026)

- **What:** Firefly Audio Model; text → SFX, optionally **timed by your voice** (record
  "pshh… BOOM" and the effect follows its timing and intensity). Generally available since
  2026-08-20 in the Firefly app (with Generate Music and Generate Speech) and inside the
  Premiere timeline (Generative Media tool).
- **Good at:** client-safe one-shots and short sequences; timing to a performed rhythm;
  4 variations per generation.
- **Bad at:** scripting (no documented public audio API — it is an app feature; check
  Firefly Services for API status before promising automation), long beds (≤ 30 s).
- **Max length:** 30 s per variation; reference uploads ≤ 30 s. **Loop:** no.
- **Cost:** Firefly generative credits (Creative Cloud / Firefly plans).
- **Licence:** Adobe markets Firefly-model output as commercially safe (trained on licensed
  content) and usable in client projects; partner models offered in the same app are *not*
  covered — make sure the Firefly Audio Model is selected. `terms: "generated"`,
  `note: "Firefly Audio Model, <plan>"`.

## Agent workflow (no API)

1. Write the prompt and target duration into `cue.query.generate`.
2. Ask the user to paste it into Firefly → Generate Sound Effects (or Premiere → Generative
   Media → Sound effects), set duration, optionally record the voice timing, pick a variation,
   download WAV into `audio/gen/`.
3. Continue at Build with `file` set.

## Prompt recipe

Short, concrete, one event; the voice reference handles rhythm, so leave timing words out
when you use it.

| Role | Prompt |
|---|---|
| impact | `heavy wooden door slamming shut, close` |
| whoosh | `fast whoosh passing by, airy` |
| ui | `soft digital button click` |
| foley | `footsteps on gravel, slow walk` |
| ambience | `busy café ambience, cups and quiet chatter` |
| riser | `rising cinematic tension swell` |
| stinger | `cinematic hit with a metallic ring` |
| design | `magic spell shimmer with sparkles` |

Voice-timed examples: hum a rising "ooooOOO" for a riser length; say "ka-chunk" for a
mechanism; "tsss—BOOM" for a fuse into explosion.
