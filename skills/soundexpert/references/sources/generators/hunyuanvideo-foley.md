> Read when: you need higher-fidelity video-synced foley from open weights and have a 8–20 GB GPU — `tool: "hunyuanvideo-foley"`.

# HunyuanVideo-Foley (Tencent, open weights)

- **What:** video + text → 48 kHz audio (multimodal diffusion transformer, Aug 2025;
  XL variant Sep 2025). Code: github.com/Tencent-Hunyuan/HunyuanVideo-Foley.
- **Good at:** clean, full-band foley and SFX that follow the picture; better fidelity and
  text adherence than MMAudio in the authors' and third-party benchmarks.
- **Bad at:** long clips (built for short clips, ~10 s), isolated layers (one mixed stem),
  stylised cartoon design, speed (minutes per clip on consumer GPUs).
- **Loop:** no. **Output:** 48 kHz.
- **Hardware:** XXL 20 GB VRAM (12 GB with `--enable_offload`); XL 16 GB (8 GB offload).
- **Licence (conservative reading):** code MIT; the GitHub README puts weights under
  **CC BY-NC 4.0**, the Hugging Face NOTICE under the Tencent Hunyuan Community Licence,
  whose territory **excludes the EU, UK and South Korea**. → `personal` use outside those
  territories, or timing guide only. `terms: "generated-NC"`.

## Run

```bash
git clone https://github.com/Tencent-Hunyuan/HunyuanVideo-Foley && cd HunyuanVideo-Foley
pip install -r requirements.txt
huggingface-cli download tencent/HunyuanVideo-Foley --local-dir ./weights
python3 infer.py --model_path ./weights --model_size xl \
  --single_video shot12.mp4 --single_prompt "footsteps on wet gravel, light rain" \
  --output_dir out/ --enable_offload
# batch: --csv_path list.csv (columns per assets/test.csv)
```

## Prompt recipe

Same as `mmaudio.md`: the picture gives timing, the text names the sources —
`<action> on <surface>, <secondary element>, <space>`. Keep it to the audible things;
2–3 takes; replace weak hero hits with found/designed cues.
