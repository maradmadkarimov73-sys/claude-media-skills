> Read when: delivering a cue sheet into FMOD Studio (game middleware) — building events from cues.

# FMOD Studio

FMOD events are triggered by the game; a cue sheet maps to **one event per linear
sequence** (cutscene, trailer moment, UI flow) with sounds placed on its timeline, or to
**one event per cue** for gameplay sounds.

## Scripted import (Studio scripting, JavaScript; Scripts menu or Window → Console)

```js
// place cues on one timeline event; c = {id, path, start, dur, gainDb, bus}
var ev = studio.project.create("Event"); ev.name = "SE_Intro";
ev.folder = studio.project.workspace.masterEventFolder;
var tracks = {};
cues.forEach(function (c) {
  var tr = tracks[c.bus] || (tracks[c.bus] = ev.addGroupTrack(c.bus.toUpperCase()));
  var snd = tr.addSound(ev.timeline, "SingleSound", c.start, c.dur);   // parameter sheet, type, start s, length s
  snd.audioFile = studio.project.importAudioFile(c.path);              // absolute path
  snd.name = c.id;
  snd.volume = c.gainDb;                                                // dB
});
```

- `Event.addGroupTrack(name)` and `GroupTrack.addSound(parameter, soundType, start, length)`
  are in the 2.02/2.03 Scripting API reference; check `importAudioFile` and property names
  (`volume`, `startOffset`) in your version's reference (Help → Scripting API) before running
  on a real project. FMOD ships example scripts in its built-in scripts directory.
- Head trim (`trim.in_s`): set the instrument's **Start Offset** (percentage of the file in
  the UI) or bake.
- Overlaps on one group track are fine (instruments may overlap; they mix).
- Fades: drag instrument fade-in/out handles, or bake.
- Variation for gameplay cues: `MultiSound` instrument with all variation files +
  pitch/volume **Randomization** modulators (±1–3 st, ±2 dB).

## Buses, ducking, loudness

- Mixer: group buses `DX`, `MUSIC`, `SFX`, `AMB`; route group tracks/events there;
  bus fader = `buses[].gain_db`.
- Ducking: **Sidechain** effect on `DX` → **Compressor** (sidechain input) on `MUSIC`;
  or a **Snapshot** triggered with dialogue. Depth/attack/release from `buses[].duck`.
- Loudness: FMOD's **Loudness Meter** effect on the master bus (LUFS integrated,
  true peak) while auditioning; or record in the game and run `scripts/se.py loudness`.
- Build banks; raw WAVs stay out of the shipped game (licences: `../sources/licensing.md`).
