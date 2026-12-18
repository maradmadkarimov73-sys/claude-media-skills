> Read when: generating foley/SFX synced to a short video clip with MMAudio (open-source video-to-audio) — `tool: "mmaudio"`.

# MMAudio (video → audio, open source)

- **What:** Flow-matching model (Cheng et al., CVPR 2025) that watches a clip and writes
  matching audio; optional text prompt steers it. Code: github.com/hkchengrex/MMAudio.
- **Good at:** first-pass foley and hard effects that follow motion (hits, steps, splashes,
  engines, crowds) with ~frame-level onset sync; quick "temp track" for a whole shot.
- **Bad at:** clean isolated layers (you get one mixed stem), stylised/cartoon design,
  anything not visible, long clips (trained on 8 s; longer drifts), speech (unintelligible).
- **Max length:** 8 s default (`--duration`); split longer shots into ≤ 8 s overlapping
  windows and crossfade 0.5 s.
- **Loop:** no. **Output:** 44.1 kHz (`large_44k_v2`) or 16 kHz models.
- **Cost:** free locally (≈6 GB GPU memory in 16-bit); hosted runs on Replicate / fal /
  Hugging Face Spaces.
- **Licence:** code MIT; **checkpoints CC BY-NC 4.0** (repo README, Dec 2026; the Hugging
  Face card says MIT — the README is stricter, follow it). Authors "do not guarantee" commercial
  suitability (trained on AudioSet, VGGSound, AudioCaps, WavCaps, Freesound). → `personal`
  projects, or as a **timing guide** for commercial work (keep the onsets, replace the audio).
  Record `terms: "generated-NC"`, note `mmaudio large_44k_v2`.

## Run

```bash
git clone https://github.com/hkchengrex/MMAudio && cd MMAudio && pip install -e .
python demo.py --variant large_44k_v2 --video shot12.mp4 --duration 8 \
  --prompt "footsteps on wet gravel, rain" --negative_prompt "music, speech" \
  --cfg_strength 4.5 --num_steps 25 --seed 42 --output out/
# → out/shot12.flac (+ an mp4 with the audio muxed, unless --skip_video_composite)
```

Text-only mode (no `--video`) also works as a text-to-audio model, weaker than dedicated ones.

## Prompt recipe

The video does most of the work; the prompt names **what should be heard** and the
negative prompt removes what should not.

| Role | `--prompt` | `--negative_prompt` |
|---|---|---|
| foley (walk) | `footsteps on <surface>, clothing rustle` | `music, speech, wind` |
| hard-fx | `<object> hitting <surface>, impact` | `music, speech` |
| vehicle | `<car/motorbike> engine passing by, tyres on asphalt` | `music, speech, horn` |
| ambience under action | `<place> ambience, <elements>` | `music, speech` |
| splash/water | `water splashing, droplets` | `music` |

`--cfg_strength` 3–6: higher = more prompt-literal, less natural. Generate 3 seeds.

## Using the result

1. Import as one `foley` cue per shot (`anchor: {t: <shot start>}`, `sync_point_s: 0`).
2. Listen for the hero hits: replace or reinforce them with found/designed cues (their own
   cues, own sync points) — MMAudio hits are usually too soft.
3. Use its onsets as a timing map: `scripts/se.py onsets out/shot12.flac` → candidate
   `moments` for the foley pass.

## Other open video-to-audio models (Dec 2026)

| Model | Note |
|---|---|
| HunyuanVideo-Foley (Tencent) | higher fidelity 48 kHz; heavy GPU; licence excludes EU/UK/KR → `hunyuanvideo-foley.md` |
| ThinkSound (Alibaba FunAudioLLM) | Apache-2.0; chain-of-thought editing of parts of the audio; good for "add X to this clip" |
| Kling video-to-audio | hosted; SFX + music in one call; optional ASMR mode |
| Mirelo SFX 2.0 | hosted; best for whole edits up to 10 min → `mirelo.md` |
