> Read when: putting a cue sheet into any editor that imports OpenTimelineIO (Resolve, Premiere 26+, Avid, others) or converting it to FCP XML/EDL — the shared interchange path all other adapters use.

# OTIO interchange (shared path for editors)

**Finding:** one interchange file covers most editors in 2026. OpenTimelineIO (`.otio`,
plain JSON, ASWF) imports natively in DaVinci Resolve (18.5+), Premiere Pro (26.0.1+,
Feb 2026), Avid Media Composer (2025.6+) and Nuke Studio/Hiero; the `otio-fcp-adapter`
turns it into FCP7 XML (Premiere ≤ 25, many others). Final Cut needs FCPXML
(`final-cut.md`). OTIO carries *placement*; it has no standard field for gain/fades/pitch —
those are put in clip metadata and either **baked into the files** (robust) or applied by
the tool's script (per-tool file).

## Placement rule (all adapters)

```
start_on_timeline = moment.t + offset_ms/1000 − sync_point_s     (or anchor.t − sync_point_s)
if start < 0: trim the file's head by −start and start at 0
source_in  = trim.in_s (default 0);   source_out = trim.out_s (default file length)
duration   = min(source_out − source_in, duration_s if set)
```

Overlapping cues go on separate tracks. Sound may lead picture by ≤ 1 frame, never lag:
when a tool snaps to frames, round the start **down** (`floor(start*fps)/fps`).

## Step 1 — bake per-cue processing (recommended for any NLE)

Print each cue's gain, fades, pitch and trim into its own file so the editor only places
clips (identical result everywhere, survives any interchange):

```bash
# c12: trim 0.0–1.5 s, +2 st pitch (varispeed), −3 dB, 5 ms fade-in, 200 ms fade-out
ffmpeg -ss 0 -t 1.5 -i audio/sfx/c12.wav -af "asetrate=48000*pow(2\,2/12),aresample=48000,\
volume=-3dB,afade=t=in:d=0.005,areverse,afade=t=in:d=0.2,areverse" -c:a pcm_s24le print/c12.wav
```

Varispeed pitch shortens/lengthens the file (×2^(−st/12)); re-run `se.py onsets` on the
print to refresh `sync_point_s`, or keep pitch ≤ ±2 st on cues with late sync points.
Beds longer than their file: loop first (`../sources/generators/procedural.md` → loop).
Then point `file` at `print/…` in a copy of the cue sheet (or pass it to the converter).
Bus/ducking/loudness are the Level stage (`../mix/`); in an NLE, do bus gain on the track
mixer and run `se.py loudness` on the exported mix.

## Step 2 — cue sheet → .otio (stdlib + ffprobe, tested with OTIO 0.18)

Save as `cues2otio.py`; run `python3 cues2otio.py soundexpert.cues.json cues.otio`.

```python
#!/usr/bin/env python3
"""cue sheet -> OpenTimelineIO JSON (.otio). Stdlib + ffprobe. Usage: cues2otio.py cues.json out.otio"""
import json, os, subprocess, sys
cs = json.load(open(sys.argv[1])); base = os.path.dirname(os.path.abspath(sys.argv[1]))
fps = cs["project"]["fps"]; moments = {m["id"]: m["t"] for m in cs["moments"]}
def rt(s): return {"OTIO_SCHEMA": "RationalTime.1", "rate": fps, "value": round(s * fps, 3)}
def tr(a, d): return {"OTIO_SCHEMA": "TimeRange.1", "start_time": rt(a), "duration": rt(d)}
def length(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "csv=p=0", p], capture_output=True, text=True).stdout)
items = []
for c in cs["cues"]:
    if not c.get("file") or c["status"] in ("planned", "rejected"): continue
    a = c["anchor"]
    t = (moments[a["moment"]] + a.get("offset_ms", 0) / 1000) if "moment" in a else a["t"]
    t -= c.get("sync_point_s", 0)
    path = os.path.join(base, c["file"]); flen = length(path)
    src_in = c.get("trim", {}).get("in_s", 0); src_out = c.get("trim", {}).get("out_s", flen)
    if t < 0: src_in, t = src_in - t, 0.0          # sound starts before 0: cut its head
    dur = min(src_out - src_in, c.get("duration_s", src_out - src_in))  # beds longer than file: loop upstream
    items.append((t, dur, c, path, flen, src_in))
tracks = []                                          # greedy: first track whose last clip has ended
for it in sorted(items, key=lambda x: x[0]):
    for tk in tracks:
        if tk[-1][0] + tk[-1][1] <= it[0] + 1e-6: tk.append(it); break
    else: tracks.append([it])
def clip(t, dur, c, path, flen, src_in):
    md = {k: c[k] for k in ("id", "role", "bus", "gain_db", "fade_in_ms", "fade_out_ms",
          "pitch_semitones", "pan", "layer", "group", "license") if k in c}
    return {"OTIO_SCHEMA": "Clip.2", "name": c["id"], "source_range": tr(src_in, dur),
            "media_references": {"DEFAULT_MEDIA": {"OTIO_SCHEMA": "ExternalReference.1",
                "target_url": "file://" + path, "available_range": tr(0, flen)}},
            "active_media_reference_key": "DEFAULT_MEDIA", "metadata": {"soundexpert": md}}
otio_tracks = []
for i, tk in enumerate(tracks):
    kids, head = [], 0.0
    for it in tk:
        if it[0] > head: kids.append({"OTIO_SCHEMA": "Gap.1", "source_range": tr(0, it[0] - head)})
        kids.append(clip(*it)); head = it[0] + it[1]
    otio_tracks.append({"OTIO_SCHEMA": "Track.1", "name": f"SE {i+1}", "kind": "Audio", "children": kids})
json.dump({"OTIO_SCHEMA": "Timeline.1", "name": cs["project"].get("title", "SoundExpert"),
           "global_start_time": rt(0), "tracks": {"OTIO_SCHEMA": "Stack.1", "name": "tracks",
           "children": otio_tracks}}, open(sys.argv[2], "w"), indent=1)
```

Each clip keeps `metadata.soundexpert` = id, role, bus, gain_db, fades, pitch, pan, licence
— tools that read OTIO metadata (Resolve/Premiere scripts) can apply them; others ignore it.

## Step 3 — convert when a tool wants another format

```bash
pip install opentimelineio otio-fcp-adapter
otioconvert -i cues.otio -o cues.xml          # FCP7 XML (xmeml): Premiere any version, Resolve, Vegas
```

Tested Dec 2026 (OTIO 0.18.1): FCP7 XML export works for audio-only timelines; the FCPXML
and CMX3600 EDL adapters both fail on audio-only timelines — write FCPXML directly
(`final-cut.md`); skip EDL (one track, no metadata) altogether.

## Per tool

| Tool | Import path | Gain/fades |
|---|---|---|
| DaVinci Resolve | File → Import → Timeline → `.otio` | bake, or script `SetProperty("Volume")` — `davinci-resolve.md` |
| Premiere Pro 26+ | File → Import → `.otio`; ≤ 25: `.xml` (FCP7) | bake, or UXP/ExtendScript — `premiere.md` |
| Final Cut Pro | File → Import → XML (`.fcpxml`) | `adjust-volume` in the FCPXML |
| Avid Media Composer | OTIO import (2025.6+) | bake |
| After Effects / CapCut / Remotion / engines | own script, no OTIO | per-tool file |
