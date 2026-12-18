> Read when: there is no editor — you render, measure and mux with ffmpeg (directly or through `scripts/se.py`).

# Adapter: ffmpeg (and se.py)

`scripts/se.py` wraps everything here. Use it first; drop to raw ffmpeg only
for what it does not do (per-cue EQ, reverb, sidechain compression,
surround). Needs ffmpeg ≥ 5 on PATH (tested 8.1).

## The whole loop with se.py

```bash
S=skills/soundexpert/scripts/se.py
python3 $S hits clip.mp4 > hits.json            # Spot: candidate moments
python3 $S onsets impact.wav                    # Build: sync_point_s per file
python3 $S loudness impact.wav                  # Level: per-file level for gain_db
python3 $S validate soundexpert.cues.json       # any stage: contract + invariants
python3 $S mix soundexpert.cues.json -o out/mix.wav --mux out/clip_sound.mp4 --stems out/stems
python3 $S loudness out/mix.wav --platform youtube   # Review: exit 1 if out of spec
```

All commands print JSON to stdout, problems to stderr; exit 0 ok, 1 checked
and failed, 2 error. `--help` on each command lists options and examples.

## What `se.py mix` builds (so you can reproduce or extend it)

One-shots (no `duration_s`; not music/ambience/dialogue) are first measured
with `volumedetect` and gained so their sample peak is −1 dBFS; that gain is
added to `gain_db` in the `volume` step below (`--no-peak-normalize` skips it).

Per cue (one input each; `-stream_loop -1` when `duration_s` > file):

```
[k:a] pan=stereo|c0=c0|c1=c0            (mono sources only: unity both sides)
      aresample=48000, aformat=fltp:stereo
      atrim=start=IN:end=OUT, asetpts=PTS-STARTPTS          trim
      asetrate=48000*R, aresample=48000                     pitch (varispeed, R=2^(st/12))
      atrim=start=HEAD:duration=LEN, asetpts=PTS-STARTPTS   head cut / duration / project end
      afade=t=in:d=FI, afade=t=out:st=LEN-FO:d=FO            fades (2 ms / 10 ms anti-click defaults)
      volume=GdB, pan=stereo|c0=gl*c0|c1=gr*c1               gain, constant-power balance
      adelay=delays=NS:all=1                                 placement in samples
```

Placement: `START = anchor_time − (sync_point_s − trim.in_s) / R`, where
`anchor_time = moment.t + offset_ms/1000` (or `anchor.t`). If START < 0 the
head is cut (HEAD = −START) so the sync instant still lands.

Per bus: `amix=inputs=n:normalize=0:duration=longest`, `apad`+`atrim` to the
project length, `volume` (bus gain), then ducking:

```
asetnsamples=n=240, volume=eval=frame:volume='1-(1-g)*max(ramp1, ramp2, ...)'
ramp_i = min(clip((t-(s_i-A))/A,0,1), clip(1-(t-e_i)/Rl,0,1))
```

Master: `amix` of buses (normalize=0), written as 32-bit float. Then:

1. measure (`ebur128=peak=true`), gain = target − integrated;
2. if true peak + gain > ceiling − 0.3:
   `volume=GdB,aresample=192000,alimiter=limit=L:level=0:attack=1:release=60:latency=1,aresample=48000`
   and re-measure, iterate (≤ 5) until integrated within 0.3 LU and TP ≤ ceiling;
3. otherwise plain `volume=GdB`.
4. mux: `-map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -b:a 320k -t DUR -movflags +faststart`
   (`.mov` gets PCM 24-bit).

`--print-graph` prints the exact graph. `amix` must have `normalize=0`
(otherwise it divides by input count and your gains are lies); `alimiter`
must have `level=0` (otherwise it auto-gains) and `latency=1` (otherwise it
delays the output by its look-ahead).

## Verifying an export

```bash
python3 se.py loudness delivered.mp4 --reference out/mix.wav   # exit 1 = not the intended mix
```

Decodes both to mono 4 kHz, finds the offset by envelope cross-correlation
(±0.5 s), confirms the signal by waveform correlation on the loudest 3 s,
then checks every 2 s window, loudness, true peak and duration. AAC at
320k correlates above 0.99 with its source; a missing stem drops some
windows below 0.8. Plain ffmpeg has no offset finder; `axcorrelate` gives
a windowed zero-lag correlation stream only (useful once the offset is 0).

## Measuring

```bash
ffmpeg -nostats -i mix.wav -filter_complex ebur128=peak=true -f null -        # I, LRA, TP summary
ffmpeg -i mix.wav -af loudnorm=print_format=json -f null -                     # I, TP, LRA, threshold as JSON
ffmpeg -i mix.wav -af astats=metadata=1:reset=0 -f null -                      # DC, peaks, RMS
```

Mono check: `ffmpeg -i mix.wav -ac 1 mono.wav`. Phone proxy:
`ffmpeg -i mix.wav -af "highpass=f=200,lowpass=f=8000" phone.wav`.

## loudnorm two-pass (alternative normaliser)

When you are not using `se.py mix` (e.g. normalising an existing mix):

```bash
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1:LRA=11:print_format=json -f null - 2> pass1.txt
# read input_i, input_tp, input_lra, input_thresh, target_offset from the JSON
ffmpeg -i in.wav -af loudnorm=I=-14:TP=-1:LRA=11:measured_I=..:measured_TP=..:measured_LRA=..:measured_thresh=..:offset=..:linear=true -ar 48000 out.wav
```

- `linear=true` = one static gain (what you want). If the target would
  push TP over, loudnorm silently falls back to **dynamic** mode (it
  compresses); check `normalization_type` in the second pass JSON.
- loudnorm upsamples internally to 192 kHz; always add `-ar 48000`.
- Single-pass loudnorm is dynamic and audibly pumps; never use it for
  finished sound design.

## Recipes se.py does not cover

| Need | Filter |
|------|--------|
| Signal-following duck | `[dx]asplit[dx][key];[music][key]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400[m]` |
| EQ a file | `highpass=f=100,equalizer=f=2500:t=q:w=1:g=-3,lowpass=f=12000` |
| Crude room | `aecho=0.8:0.6:40\|70:0.3\|0.2` ; real space: `afir` with an IR (`[a][ir]afir`) |
| Pitch without speed change | `rubberband=pitch=1.122` (if built with librubberband) or `asetrate,aresample,atempo` |
| Time-stretch only | `atempo=0.9` (0.5–2.0 per instance; chain for more) |
| Reverse (reverse cymbal, riser) | `areverse` |
| Merge to multichannel | `amerge=inputs=6` + `pan=5.1\|...` |
| Trim silence at head | `silenceremove=start_periods=1:start_threshold=-50dB` |
| Normalise a single SFX file to −1 dBTP peak | measure, then `volume` — never `loudnorm` on a 200 ms file |
| Keep original picture audio under the design | add `-i video` audio as another `amix` input at −6…−20 dB |

## Pitfalls

- `adelay` in ms rounds; use samples (`NS`) for frame accuracy.
- `-shortest` can cut a mix early when the picture is shorter; prefer
  `-t` with the project duration.
- Variable-frame-rate phone video: `hits` resamples to constant fps; moment
  times are seconds, so they stay valid — but cut on a CFR transcode
  (`-fps_mode cfr`) before editing elsewhere.
- Long filter graphs: pass via a script file (`-filter_complex_script`
  / `-/filter_complex` on ffmpeg ≥ 7.1), not argv.

## Sources

ffmpeg-filters documentation (ebur128, loudnorm, alimiter, amix,
sidechaincompress, adelay, volume); ffmpeg loudnorm notes (K. Kurt,
"loudnorm" wiki); research/mix.md.
