> Read when: you want a free, offline, local text-to-audio/music model for drafts or personal projects — `tool: "audiocraft"` (Meta AudioGen / MusicGen).

# Meta AudioCraft: AudioGen and MusicGen (open source)

- **What:** AudioGen (text → SFX, 16 kHz mono, trained on 10 s clips) and MusicGen
  (text/melody → music, 32 kHz). Repo: github.com/facebookresearch/audiocraft.
- **Good at:** offline drafts, ambience/texture sketches, music sketches with melody
  conditioning; fully scriptable, seedable.
- **Bad at:** fidelity (AudioGen is 16 kHz mono — dull for final use), crisp transients,
  modern quality vs 2026 commercial models.
- **Max length:** AudioGen ~10 s natively (extend with `set_generation_params(duration=…)`,
  quality drops past ~30 s); MusicGen 30 s per window, extendable.
- **Loop:** no (crossfade recipe in `procedural.md`).
- **Cost:** free; GPU recommended (CPU works, slowly).
- **Licence:** code MIT; **weights CC BY-NC 4.0** → `personal` projects only.
  `terms: "generated-NC"`. Never use in client/product/monetised work.

## Run

```python
# pip install audiocraft   (needs torch + ffmpeg)
from audiocraft.models import AudioGen, MusicGen
from audiocraft.data.audio import audio_write
m = AudioGen.get_pretrained("facebook/audiogen-medium")
m.set_generation_params(duration=4)
wav = m.generate(["glass bottle shattering on a tiled floor",
                  "fast whoosh passing by"])          # one file per prompt
for i, w in enumerate(wav):
    audio_write(f"take{i}", w.cpu(), m.sample_rate, strategy="loudness")
mg = MusicGen.get_pretrained("facebook/musicgen-medium"); mg.set_generation_params(duration=20)
mg.generate(["lo-fi hip hop beat, 85 bpm, mellow piano, vinyl crackle, instrumental"])
```

## Prompt recipe

Short caption style (AudioCaps-like): `<source> <action> <context>` —
`a dog barks while cars pass by`, `heavy rain on a tin roof with thunder`,
`a person typing on a keyboard`. Avoid style adjectives it never saw ("cinematic") — it
understands everyday scenes better than design jargon. Upsample to 48 kHz before mixing
(`ffmpeg -i in.wav -ar 48000 out.wav`); expect a dull top end.
