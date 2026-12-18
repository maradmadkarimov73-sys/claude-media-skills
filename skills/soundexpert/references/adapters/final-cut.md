> Read when: applying a cue sheet in Final Cut Pro.

# Final Cut Pro

FCP has no scripting API; it imports **FCPXML** (File → Import → XML…). Write it directly
(the OTIO FCPXML adapter fails on audio-only timelines). Result: a new project in event
"SoundExpert" whose audio clips are connected below a gap at the derived times, with
volume set. Copy-paste them into the edit as connected clips at the same timecode, or
open the edit's project and paste at its start.

## Generator (needs `cues2otio.py` from `otio.md` in the same folder)

`python3 cues2fcpxml.py soundexpert.cues.json cues.fcpxml` — bake fades/pitch first
(`otio.md` step 1); gain is written as `adjust-volume`.

```python
#!/usr/bin/env python3
"""cue sheet -> FCPXML 1.10 (audio clips connected below a gap). Usage: cues2fcpxml.py cues.json out.fcpxml
Reuses the placement of cues2otio.py: import it from the same folder."""
import json, os, sys, math
from xml.sax.saxutils import quoteattr as q
sys.argv_backup = sys.argv; sys.argv = [sys.argv[0], sys.argv[1], os.devnull]
import cues2otio as P                                  # runs the placement, fills P.items
sys.argv = sys.argv_backup
fps = P.fps
num, den = (1001, round(fps * 1001)) if abs(fps - round(fps)) > 0.01 else (1, int(round(fps)))
def T(sec, up=False):         # timeline offsets floor (sound leads), source-ins ceil (never lags)
    f = sec * den / num
    return f"{(math.ceil(f - 1e-6) if up else math.floor(f + 1e-6)) * num}/{den}s"
total = P.cs["project"]["duration_s"]
res, clips = [], []
for i, (t, dur, c, path, flen, src_in) in enumerate(sorted(P.items, key=lambda x: x[0])):
    aid = f"a{i+1}"
    res.append(f'<asset id="{aid}" name={q(c["id"])} start="0s" duration="{T(flen)}" hasAudio="1" '
               f'audioSources="1" audioChannels="2" audioRate="48000">'
               f'<media-rep kind="original-media" src={q("file://" + path)}/></asset>')
    vol = f'<adjust-volume amount="{c.get("gain_db", 0)}dB"/>' if c.get("gain_db") else ""
    role = {"dialogue": "dialogue", "music": "music"}.get(c["role"], "effects")
    clips.append(f'<asset-clip ref="{aid}" lane="-{i+1}" offset="{T(t)}" name={q(c["id"])} '
                 f'start="{T(src_in, True)}" duration="{T(dur)}" audioRole="{role}">{vol}</asset-clip>')
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE fcpxml>
<fcpxml version="1.10">
 <resources>
  <format id="r0" frameDuration="{num}/{den}s"/>
  {"".join(res)}
 </resources>
 <library><event name="SoundExpert"><project name={q(P.cs["project"].get("title", "SoundExpert cues"))}>
  <sequence format="r0" duration="{T(total)}" tcStart="0s" tcFormat="NDF" audioLayout="stereo" audioRate="48k">
   <spine><gap name="cues" offset="0s" start="0s" duration="{T(total)}">
    {"".join(clips)}
   </gap></spine>
  </sequence></project></event></library>
</fcpxml>'''
open(sys.argv[2], "w").write(xml)
```

- Frame quantisation: FCP places connected clips on frame boundaries in the generator above.
  Offsets are floored (sound leads ≤ 1 frame), source in-points ceiled (sync instant never
  lags). For sub-frame accuracy, bake the remainder into the file's head.
- Check the project frame rate matches picture (`<format frameDuration>`); add `width`,
  `height` and a `name` like `FFVideoFormat1080p25` if FCP asks for a video format.
- Version 1.10 imports in FCP 10.6 and later.

## Gain, fades, roles (buses)

- Fades: by hand, drag the fade handles; or bake. In FCPXML a fade can be written inside
  `adjust-volume` as `<param name="amount"><fadeIn type="easeIn" duration="…s"/></param>`
  — verify in your FCP version before relying on it.
- Buses = **audio roles**: the generator assigns `dialogue`, `music`, `effects`. Create
  subroles (`effects.ambience`, `effects.ui`) via Modify → Edit Roles, then use the
  timeline index to solo/level per role, and export role stems (File → Share → Roles).
- Ducking: no auto-ducking — keyframe music volume (Option-click) under dialogue by
  `buses[].duck.depth_db`, or level in a DAW.
- Loudness: Effects → Loudness meter plug-in on the project, or export and run
  `scripts/se.py loudness`.
