> Read when: a whole edit or long shot needs a first full SFX/foley/ambience pass timed to picture via an API — `tool: "mirelo"`.

# Mirelo SFX (video → sound, hosted; checked December 2026)

- **What:** commercial video-to-SFX models (SFX 1.5, 1.6, **2.0** released 2026-10-14).
  The video is the prompt; text is optional steering. Runs on fal (and other gateways).
- **Good at:** full edits up to 10 min in one call: effects, foley, ambience following cuts
  and motion; keeps the clip's speech (`preserve_speech`); 1–4 samples per call.
- **Bad at:** precise designed hero moments (logos, stingers, trailer hits), stylised genres
  it cannot infer from picture, separated stems (one mix).
- **Max length:** 600 s (`duration`, clamped to the video length; processed in 10 s windows).
- **Loop:** no. **Output:** WAV (default), MP3, AAC, FLAC.
- **Cost (fal, sfx2.0):** $0.015 per generated second per sample ($0.010 until 2026-12-13).
  10 s × 2 samples ≈ $0.20–0.30. A 3-minute edit × 1 sample ≈ $2.70.
- **Licence:** fal lists Mirelo SFX as commercial use; check the Mirelo/fal terms page for
  the current wording and note it. `terms: "generated"`.

## API call (fal)

```bash
curl -s -X POST "https://fal.run/mirelo-ai/sfx2.0/video-to-audio" \
  -H "Authorization: Key $FAL_KEY" -H "Content-Type: application/json" \
  -d '{
    "video_url": "https://…/edit_v3.mp4",
    "text_prompt": "urban night, rain, footsteps, passing cars",
    "negative_prompt": "music, sirens",
    "preserve_speech": true,
    "duration": 120,
    "num_samples": 2,
    "seed": 7,
    "upload_audio_format": "wav"
  }'
# → {"model":"sfx-2.0","audio":[{"url":"…wav"}, …]}
```

- `video_url`: public http(s) URL, or a base64 data URI ≤ 8 MB. Long jobs: use fal's queue
  endpoint (`https://queue.fal.run/mirelo-ai/sfx2.0/video-to-audio`) and poll.
- `mirelo-ai/sfx2.0/video-to-video` returns the video with audio muxed — use the audio
  variant so you can edit.
- Python: `fal_client.subscribe("mirelo-ai/sfx2.0/video-to-audio", arguments={...})`.

## Prompt recipe

Leave `text_prompt` empty for a neutral pass. Steer only with the *world* and the *must-haves*:

| Goal | `text_prompt` | `negative_prompt` |
|---|---|---|
| realistic doc/vlog | `natural ambience, realistic foley` | `music, whoosh` |
| action | `punchy impacts, heavy footsteps, fabric movement, debris` | `music` |
| product / tech promo | `clean subtle UI sounds, soft whooshes on cuts, minimal` | `music, crowd, nature` |
| cartoon | `cartoon sound effects, boings, pops, slide whistles` | `realistic ambience, music` |
| nature | `forest, birds, wind in trees, water` | `traffic, music` |

## Using the result

1. One cue per sample → audition, keep the best (`role: "foley"`, `bus: "sfx"`,
   `anchor: {t: 0}`).
2. Treat it as the *bed of detail*. Hero moments (weight 1) still get designed cues on top;
   duck or cut the Mirelo stem under them (gain −6 to −10 dB for 200–400 ms).
3. Music stays separate (negative-prompt `music`).
