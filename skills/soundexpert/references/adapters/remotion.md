> Read when: the picture is a Remotion (React) composition and the cue sheet must play/render in it.

# Remotion

Place each cue as a `<Sequence>` holding an `<Audio>`; Remotion renders audio
sample-accurately. Use `<Audio>` from `@remotion/media` (recommended since 2025; the
older `remotion` `<Audio>`/`<Html5Audio>` take the same core props). Copy files into
`public/` and reference with `staticFile()`.

```tsx
import {Sequence, staticFile, useVideoConfig, interpolate} from 'remotion';
import {Audio} from '@remotion/media';
import cues from './soundexpert.placed.json';   // [{id, file, start, srcIn, dur, gainDb, fadeInMs, fadeOutMs}]

const db = (d: number) => Math.pow(10, d / 20);

export const SoundLayer: React.FC = () => {
  const {fps} = useVideoConfig();
  return (<>{cues.map((c) => {
    const from = Math.floor(c.start * fps);                 // sound leads ≤ 1 frame
    const len = Math.max(1, Math.round(c.dur * fps));
    const fi = (c.fadeInMs ?? 0) / 1000 * fps, fo = (c.fadeOutMs ?? 0) / 1000 * fps;
    return (
      <Sequence key={c.id} name={c.id} from={from} durationInFrames={len} layout="none">
        <Audio src={staticFile(c.file)}
          trimBefore={Math.ceil(c.srcIn * fps)}               // frames cut from the file head
          volume={(f) => db(c.gainDb ?? 0) *
            Math.min(fi ? interpolate(f, [0, fi], [0, 1], {extrapolateRight: 'clamp'}) : 1,
                     fo ? interpolate(f, [len - fo, len], [1, 0], {extrapolateLeft: 'clamp'}) : 1)} />
      </Sequence>);
  })}</>);
};
```

- `soundexpert.placed.json`: computed from the cue sheet with the `otio.md` placement rule
  (write it with a 10-line script, or read `cues.otio` and flatten).
- `volume` is linear 0–1 (dB → `10^(dB/20)`); values > 1 boost but may clip — keep ≤ 1 and
  raise elsewhere. `trimBefore` replaced `startFrom` (v4.0.319).
- Sub-frame sync: `from` is integer frames; bake the remainder into the file head if a hero
  hit must land exactly.
- Pitch: bake (`otio.md` step 1). `playbackRate` changes speed.
- Buses/ducking: no mixer — apply bus gain in `gainDb`, write ducking as volume
  envelopes (Level stage gives the curve), or render picture silent and mux the
  `scripts/se.py mix` WAV in post (simplest for loudness-exact delivery).
- Loudness: render, then `scripts/se.py loudness out.mp4`.
