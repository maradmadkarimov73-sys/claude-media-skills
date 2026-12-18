> Read when: writing `buses[].duck`, or choosing between timeline ducking and a signal-following sidechain.

# Ducking and sidechain

Ducking lowers one bus while another plays. The cue sheet expresses it on
the bus that dips: `{"id": "music", "duck": {"under": ["dx"], "depth_db": -10,
"attack_ms": 150, "release_ms": 500}}` = "music dips 10 dB whenever dx has a
cue".

## Values that work

| Dips | Under | depth_db | attack_ms | release_ms | Why |
|------|-------|----------|-----------|------------|-----|
| music | dx | −8 … −12 | 100–200 | 400–800 | intelligibility; deeper for busy music |
| music | dx (vocals in music) | −12 … −18 | 100 | 500 | sung words mask spoken ones |
| amb | dx | −3 … −6 | 200 | 800–1500 | place stays, words come forward |
| music | sfx (hero only) | −3 … −6 | 10–30 | 200–400 | lets a hit punch through; use sparingly |
| sfx | dx | −3 … −6 | 50 | 300 | busy foley under VO |
| music | music-stinger (bus music) | — | — | — | not a duck: crossfade/edit instead |

Rules:

- Depth beyond −15 dB sounds like the music stopped; if you need that, cut
  or fade the music for real.
- Release shorter than ~250 ms "pumps" audibly between words; longer than
  ~1.5 s leaves the music down through the next shot.
- Ducking is not balance. If the bed is too loud everywhere, lower its
  `gain_db`; duck only the overlap.
- In dialogue-gated deliveries (Netflix), ducking does not change the
  measured number (only dx counts) — it changes intelligibility, which is
  why you do it.

## Two kinds of ducking

| | Timeline (event) duck | Signal sidechain |
|-|----------------------|------------------|
| Key | cue spans on the key bus | the key bus audio level |
| Depth | exact (`depth_db`) | depends on key level, threshold, ratio |
| Look-ahead | yes: dip starts `attack_ms` before the cue | no (reacts after onset unless delayed) |
| Pauses between words | stays down for the whole cue | releases in pauses (can pump) |
| Deterministic | yes — same render every time | no |
| `se.py mix` | **default and only mode** | recipe below (ffmpeg) |

Timeline ducking in `se.py mix`: spans of key cues closer than
attack+release are merged (no up-down flapping between lines); the gain
curve ramps linearly in amplitude over attack/release, evaluated every 5 ms.

If dialogue has long pauses inside one file, split it into several cues
(one per phrase) so the music breathes between them — that gives the
musical result of a sidechain with the determinism of a timeline.

## Sidechain recipe (ffmpeg, signal-following)

```
[music][dxkey]sidechaincompress=threshold=0.03:ratio=8:attack=20:release=400:makeup=1[music_ducked]
```

- `threshold` linear (0.03 ≈ −30 dBFS); `ratio` 4–10; gain reduction ≈
  (key level − threshold) × (1 − 1/ratio): with dx at −18 dBFS and threshold
  −30 → 12 dB over, ratio 8 → ≈ −10.5 dB.
- Split the key first: `[dx]asplit=2[dx][dxkey]`.
- Delay the music by the attack (`adelay`) if onsets must not leak.
Full graph: `adapters/ffmpeg.md`.

## In editors / DAWs / engines

- Editors: volume keyframes on the music track (that is timeline ducking),
  or the editor's auto-duck feature keyed from the dialogue track.
- DAW: compressor on music bus, sidechain from dx bus, settings above.
- Game engines/middleware: snapshot/state ducking on dialogue events
  (Wwise "auto-ducking", FMOD sidechain/snapshot) — values from the table.

## Sources

EBU Tech 3343 (production guidance on dialogue vs background);
ffmpeg filters documentation (`sidechaincompress`, `volume` eval=frame);
practitioner values (broadcast mix practice, Wwise/FMOD docs) —
research/mix.md.
