> Read when: the video is a HyperFrames composition (HTML rendered to video).

# HyperFrames

HyperFrames (HeyGen, open source) renders an HTML page to video. Audio is an
invisible `<audio>` clip timed by data attributes. The framework handles
playback and sync. Docs: hyperframes.heygen.com, reference "HTML schema" and
"Data attributes".

## Path 1: one mix (default)

```bash
python3 se.py mix soundexpert.cues.json -o assets/mix.wav
```

```html
<audio id="sound" src="assets/mix.wav" data-start="0" data-volume="1"></audio>
```

The mix already holds every gain, fade, duck and the loudness target, so keep
`data-volume="1"`.

## Path 3: cue by cue

Use this when the author will keep editing timing in HTML. Give each cue one
`<audio>` element:

| Cue sheet | HyperFrames |
|---|---|
| derived time (s) | `data-start` (seconds) |
| `gain_db` | `data-volume` = 10^(gain_db/20), capped at 1. Bake louder gains into the file. |
| `id` | `id` (keep `c…` ids so re-runs find their element) |
| fades, pitch, trim, pan, ducking | Not attributes: bake them into the file first. |

```html
<audio id="c12" src="assets/sfx/c12.wav" data-start="2.367" data-volume="0.71"></audio>
```

- Audio elements are invisible: do not give them `class="clip"`.
- `data-start` may name another clip's id, meaning "when that clip ends". Do
  not use that for sound: sync must follow the derived time, not a clip edge.
- Loudness is not measured by the framework. After rendering, run
  `se.py loudness out.mp4 --reference assets/mix.wav` (path 1), or
  `se.py loudness out.mp4` against the target (path 3).

## Gotchas

- Spot from the rendered video (`se.py hits out.mp4`), not from the HTML. CSS
  easing moves the frame the eye locks on.
- Re-render after any timing change in the page, then re-run `hits`, because
  moments shift.

Sources: hyperframes.heygen.com/reference/html-schema,
hyperframes.heygen.com/concepts/data-attributes (checked 2026-12-08).
