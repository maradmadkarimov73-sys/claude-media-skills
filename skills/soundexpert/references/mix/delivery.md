> Read when: choosing sample rate, bit depth, file format, stems or naming for what you hand over.

# Delivery

## Working format

| Setting | Value | Why |
|---------|-------|-----|
| Sample rate | **48 kHz** | video, broadcast, streaming and games standard; `se.py mix` renders at 48 kHz |
| Bit depth (masters) | 24-bit PCM (`--bit-depth 24`, default) | 144 dB range; 16-bit only for final consumer files |
| Intermediates | 32-bit float | headroom while processing; `se.py` uses float internally |
| Sources at 44.1 kHz | fine — resampled on render | never mix rates in a DAW session without conversion |
| 96 kHz sources | keep for sound design (pitching down stays clean); deliver 48 | |

## What to hand over, by destination

| Destination | Deliver | Audio codec in container |
|-------------|---------|--------------------------|
| Social upload (TikTok, Reels, Shorts) | MP4 with AAC-LC 320 kbps 48 kHz stereo | `se.py mix --mux out.mp4` |
| YouTube | MP4/MOV, AAC 320k or PCM in MOV | platform re-encodes to Opus/AAC |
| Client/editor review | MP4 (AAC) + WAV mix | |
| Editor / colourist / mixer finishing | WAV 48k/24 mix **plus stems** | `--stems dir` (one WAV per bus) |
| Broadcast | spec sheet (often MXF/MOV PCM, 2.0 + 5.1, EBU R 128) | measure every stem and mix |
| Netflix / OTT | 5.1 + 2.0 printmasters + M&E + stems per spec | out of scope for `se.py` beyond stereo stems |
| Games | individual assets, WAV 48k/24 (or 16), mono for point sources, loop points clean | the engine encodes (Vorbis/Opus/ADPCM) |
| Web/app UI sounds | WAV masters; ship AAC/MP3/Opus at 48 kHz, ≤ 100 ms silence head | trim heads to the transient (< 5 ms) |

## Stems

Stems are the buses rendered separately so a finishing mixer (or you, next
week) can rebalance without re-building. Standard set = our buses:
`dx`, `music`, `sfx`, `amb` (+ `mix`). Rules:

- Same length, same start (0), same sample rate; they must **sum to the
  mix** (`se.py --stems` applies the same master gain, no limiter, so the sum
  can peak above the mix's ceiling — that is expected).
- M&E (music and effects, for dubbing) = mix minus `dx`. Keep any sound that
  is not dialogue out of `dx` (no effects baked into VO files).
- Name: `<project>_<version>_<bus>.wav`, e.g. `promo_v3_music.wav`.

## Head, tail, sync

- Audio starts at the picture's first frame (0 s). No pre-roll in
  social/web deliveries. Broadcast may require 2-pop and bars/tone — per
  sheet.
- Length = picture length exactly (`se.py` trims to `project.duration_s`;
  mux uses `-t` to the same value).
- Check the muxed file: `ffprobe` shows video and audio durations within one
  frame.

## Licence and credits (part of delivery)

Hand over a credits list with every placed cue's `license.source`, `id`,
`terms`, `attribution`. CC-BY sounds require the attribution text where the
piece is published (description/credits). `se.py validate` fails if a
placed cue has no licence.

## Lossy encoding headroom

AAC at 128–320 kbps can add 0.5–1 dB inter-sample peaks; Opus similar.
Masters at −1 dBTP survive; hotter masters clip after encoding. For
low-bitrate targets (< 128 kbps) use −2 dBTP.

## Sources

EBU R 128 / Tech 3343 (delivery levels); Netflix delivery specs; YouTube
recommended upload settings (AAC-LC, 48 kHz); AES TD1008 (encoder
headroom); research/mix.md.
