> Read when: applying a cue sheet in DaVinci Resolve (Edit/Fairlight pages).

# DaVinci Resolve

**Default path:** bake processing, write `.otio`, import (`otio.md`).
File → Import → Timeline… → `cues.otio` → choose "Automatically import source clips into
media pool". It becomes a new timeline whose audio tracks hold the cues at the derived
times. Copy its audio tracks (select all audio, Cmd/Ctrl+C) and paste at the timeline start into the
picture timeline on empty tracks, or nest it. Check the first hero cue against picture.

## Scripted path (Python, Resolve 18.5+; Studio, or the free version's Workspace → Console)

```python
import math, DaVinciResolveScript as dvr          # inside Resolve's console: resolve is predefined
resolve = dvr.scriptapp("Resolve")
proj = resolve.GetProjectManager().GetCurrentProject()
mp, tl = proj.GetMediaPool(), proj.GetCurrentTimeline()
fps = float(tl.GetSetting("timelineFrameRate")); t0 = tl.GetStartFrame()
tl.AddTrack("audio", "stereo")              # one new track per overlap layer
n = tl.GetTrackCount("audio")
for cue in placed:                           # placed = [(abs_path, start_s, in_s, dur_s), ...] from otio.md rule
    path, start, src_in, dur = cue
    item = mp.ImportMedia([path])[0]
    mp.AppendToTimeline([{
        "mediaPoolItem": item, "mediaType": 2,          # 2 = audio only
        "startFrame": math.ceil(src_in * fps), "endFrame": int((src_in + dur) * fps),  # ceil: never lag; endFrame exclusive
        "trackIndex": n, "recordFrame": t0 + int(start * fps)}])   # int() floors → sound leads ≤ 1 frame
```

- `trackIndex`/`recordFrame` keys are documented since 18.5; verify against
  Help → Documentation → Developer for your version.
- Frame-quantised: Resolve's edit timeline places audio on frame boundaries. For sub-frame
  sync use Fairlight (nudge by subframe) or bake the offset into the file's head.
- **Moments as markers** (great for review):
  `tl.AddMarker(int(m["t"]*fps), "Blue", m["id"], m.get("what",""), 1)`.

## Gain, fades, buses

- Gain/fades are not reliably settable per clip through the API → bake (`otio.md` step 1),
  or set by hand: clip Inspector → Volume (dB); fade handles at clip corners.
- Buses: Fairlight → Bus Format: create `DX`, `MUSIC`, `SFX`, `AMB` (stereo/5.1), route
  each track by role; set bus fader to `buses[].gain_db`.
- Ducking: Fairlight → Dynamics on MUSIC with sidechain from DX ("Key" input) —
  depth/attack/release from `buses[].duck`.
- Loudness: Fairlight → Loudness meter (set to the target platform), or export the mix and
  run `scripts/se.py loudness`.
