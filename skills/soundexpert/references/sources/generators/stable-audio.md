> Read when: generating textures, drones, risers, ambience beds or long design files with Stable Audio (API or open weights) — `tool: "stable-audio"`.

# Stable Audio (Stability AI, checked December 2026)

- **Family:** Stable Audio 3.0 (May 2026: Large via API; Small, Small SFX, Medium as open
  weights on Hugging Face), Stable Audio 2.5 (API), Stable Audio Open 1.0 / Open Small (older
  open weights, 47 s / 11 s).
- **Good at:** evolving textures, drones, ambience beds, risers, sci-fi/design layers,
  musical beds and loops, long files; seed control → reproducible variations.
- **Bad at:** crisp single transients (impacts/clicks are softer than library hits), exact
  realistic foley, speech. Layer it under a found transient.
- **Max length:** API 3.0 up to 380 s; API 2.5 up to 190 s (default 190 — always set
  `duration`!). Open 3.0 Small / Small SFX ~2 min.
- **Loop:** no flag; render 2 s longer and crossfade (`procedural.md` → loop recipe).
- **Cost:** API 8 credits ($0.08) per successful generation for 2.5 and 3.0
  (`stable-audio-2` = 20 credits). Open weights: free, GPU needed (Small runs on laptops).
- **Licence:** trained on licensed data (AudioSparx; 2.5 pre-trained on Freesound
  licensed data). Open weights: Stability AI Community License — free commercial use under
  US $1M annual revenue, enterprise licence above. API outputs: commercial per Stability's
  terms. Record `terms: "generated"`, note model + licence tier.

## API call (2.5, synchronous)

```bash
curl -s -X POST "https://api.stability.ai/v2beta/audio/stable-audio-2/text-to-audio" \
  -H "authorization: Bearer $STABILITY_API_KEY" -H "accept: audio/*" \
  -F model=stable-audio-2.5 \
  -F prompt="Dark sci-fi drone, slowly evolving metallic resonance, low rumble, distant pulses, wide stereo" \
  -F duration=20 -F seed=1234 -F steps=8 -F cfg_scale=1 -F output_format=wav \
  -o c31_seed1234.wav
```

- `model` **must** be `stable-audio-2.5` (default is the costlier `stable-audio-2`).
- `seed` 0 = random; store the returned `seed` header. `steps` 4–8 (2.5). `cfg_scale` 1–25,
  default 1 for 2.5; raise to 3–5 for more literal prompt following.

## API call (3.0, asynchronous)

```bash
id=$(curl -s -X POST "https://api.stability.ai/v2beta/audio/stable-audio/text-to-audio" \
  -H "authorization: Bearer $STABILITY_API_KEY" \
  -F model=stable-audio-3 -F prompt="..." -F duration=60 -F seed=77 -F output_format=wav | jq -r .id)
# poll until HTTP 200
curl -s "https://api.stability.ai/v2beta/audio/results/$id" \
  -H "authorization: Bearer $STABILITY_API_KEY" -H "accept: audio/*" -o out.wav
```

Gateways: fal `fal-ai/stable-audio-25/text-to-audio` (`prompt`, `seconds_total` 1–190,
`num_inference_steps` 4–8, `guidance_scale`, `seed`; $0.20/request), Replicate, ComfyUI.

## Open weights (local)

```python
# pip install stable-audio-tools ; accept the model licence on Hugging Face first
from stable_audio_tools import get_pretrained_model
from stable_audio_tools.inference.generation import generate_diffusion_cond
model, cfg = get_pretrained_model("stabilityai/stable-audio-open-small")   # or a 3.0 repo id
audio = generate_diffusion_cond(model, conditioning=[{"prompt": "...", "seconds_total": 10}],
                                sample_size=cfg["sample_size"], steps=8, cfg_scale=1.0, seed=42)
```

Check the model card of the 3.0 repo for its exact sampler settings; LoRA fine-tuning on
the user's *own* recordings is documented by Stability (never on licensed library files).

## Prompt recipe

Stable Audio was trained on library/music metadata: write **comma-separated descriptors**
like a library tag line, not a sentence. Put the sound type first, then texture, motion,
space, technical words. For SFX add `sound effect`, `foley`, `field recording`; for music
add `BPM`, key, instruments, `instrumental`.

| Role | Prompt | duration |
|---|---|---|
| ambience | `Ambience, rainy city street at night, light rain on pavement, distant traffic, occasional car pass, field recording, stereo` | 30–60 |
| ambience (fantasy) | `Ambience, ancient cave, dripping water, low wind moan, distant rumble, eerie, reverberant` | 30 |
| drone / bed | `Dark drone, evolving low synth, metallic resonance, slow movement, tense, cinematic, wide stereo` | 20–60 |
| riser | `Riser, rising tension, synth and noise sweep, accelerating pulse, crescendo, cinematic, ends at peak` | on-screen build + 1 |
| whoosh | `Whoosh sound effect, fast air pass-by, swish, clean, short` | 2 |
| impact (body layer) | `Cinematic impact, deep boom, sub bass hit, long reverb tail, trailer, single hit` | 4 |
| stinger | `Orchestral stinger, brass and percussion hit, dramatic, short, reverb tail` | 4 |
| ui (set) | `UI sound effects, soft digital blips, clicks, short interface tones, clean, minimal` (then slice) | 6 |
| design | `Granular texture, glassy shimmer, swirling particles, magical, evolving, sound design` | 8 |
| music bed | `Lo-fi hip hop, 85 BPM, mellow Rhodes, dusty drums, vinyl crackle, warm, instrumental` | scene |
| logo | `Short sound logo, bright synth arpeggio rising into a warm chord, modern tech, 3 seconds` | 4 |

Style append: same table as `README.md`. Negative words are not a parameter on the API —
remove unwanted elements by being more specific, or EQ/trim in Build.

## Fixes

| Problem | Change |
|---|---|
| file is 190 s of nothing | you forgot `duration` |
| soft transient | layer a found/procedural transient; or prompt `sharp attack, punchy` and raise `cfg_scale` to 4 |
| music creeps into SFX | lead with `sound effect`, add `foley, field recording, no melody` |
| seam when looping | render +2 s and crossfade-loop |
| want variants | same prompt, seeds n, n+1, n+2 |
