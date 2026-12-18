> Read when: generating music (bed, sting, logo, song) with Google Lyria via the Gemini API or Vertex AI — `tool: "lyria"`.

# Google Lyria 3 / 3.5 (music; checked December 2026)

- **Models:** Gemini API: `lyria-3-clip-preview` (30 s), `lyria-3.5` ("a couple of minutes",
  length set in the prompt). Vertex AI: `lyria-3-clip-preview` (30 s), `lyria-3-pro-preview`
  (≤ 184 s), legacy `lyria-002` (32.8 s WAV instrumental, has seed + negative prompt).
- **Good at:** structured instrumentals and songs (vocals, lyrics in 8 languages), BPM and
  intensity control by prompt, timestamped sections, image-conditioned mood.
- **Bad at:** SFX (use an SFX model), exact length to the frame (trim/fade), iteration
  (single-turn; no seed or negative prompt in Lyria 3), artist/copyrighted-lyric requests
  (blocked).
- **Output:** 44.1 kHz stereo; MP3 192 kbps by default, WAV on `lyria-3.5` via
  `responseFormat`. **Loop:** no.
- **Watermark:** SynthID audio watermark on all output (and C2PA on Vertex). Declare AI
  music where platforms require it.
- **Cost:** per request; see Gemini / Vertex pricing pages (not listed on the model docs).
- **Licence:** Google Cloud preview terms let customers use generated output for production
  or commercial purposes; Gemini API under its terms. `terms: "generated"`,
  `note: "lyria-3.5 via Gemini API, <date>"`. Do not register it in Content ID.

## API call (Gemini API)

```bash
curl -s "https://generativelanguage.googleapis.com/v1beta/models/lyria-3.5:generateContent" \
  -H "x-goog-api-key: $GEMINI_API_KEY" -H "Content-Type: application/json" \
  -d '{
    "contents": [{"parts": [{"text": "Instrumental only, no vocals. 45-second warm lo-fi hip hop bed, 85 BPM, mellow Rhodes chords, soft dusty drums, vinyl crackle, low intensity throughout, gentle 4-second fade at the end."}]}],
    "generationConfig": {"responseModalities": ["AUDIO", "TEXT"],
                         "responseFormat": {"audio": {"mimeType": "AUDIO_WAV"}}}
  }' > resp.json
# audio = base64 in candidates[0].content.parts[*].inlineData.data (find the part with inlineData; order varies)
```

Vertex AI (Lyria 3): `POST https://aiplatform.googleapis.com/v1/projects/$PROJECT/locations/global/interactions`
with `{"model":"lyria-3-pro-preview","input":[{"type":"user_input","content":[{"type":"text","text":"…"}]}]}`;
audio comes back as base64 `audio/mpeg` in `steps[].…audio.data`.

## Prompt recipe

Order: **vocals/instrumental → length → genre → tempo → key/mode → instruments → mood
and intensity curve → structure with timestamps → ending.**

| Use | Prompt |
|---|---|
| vlog bed | `Instrumental only. 60-second upbeat acoustic pop bed, 110 BPM, ukulele, claps, light kick, bright and positive, steady low-medium intensity so voice-over sits on top, clean ending.` |
| corporate | `Instrumental only. 30-second modern corporate track, 100 BPM, soft piano, pulsing synth, light percussion, confident and optimistic, builds slightly at 0:20, resolves on a sustained chord.` |
| trailer | `Instrumental only. 90-second cinematic trailer cue: 0:00 quiet low strings and ticking pulse; 0:30 drums enter, rising tension; 1:05 big brass and percussion climax with braams; 1:25 sudden stop with a reverb tail.` |
| logo / sting | `Instrumental only. 5-second sound logo, bright synth arpeggio rising into a warm major chord, modern tech, ends cleanly.` |
| game loop | `Instrumental only. 30-second 8-bit chiptune loop, 140 BPM, square-wave lead, energetic, same intensity start to end, ends where it began for looping.` |
| emotional | `Instrumental only. 2-minute slow piano and strings piece, 70 BPM, D minor, tender and hopeful, gradual swell from 1:00, soft ending.` |

Music-under-dialogue rule: ask for "steady low intensity", "no lead melody in the midrange",
"sparse arrangement" — leaves room for voice (the Level stage still ducks it).
