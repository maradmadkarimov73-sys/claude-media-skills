> Read when: applying a cue sheet in Adobe Premiere Pro.

# Premiere Pro

**Default path:** bake processing, write `.otio`, import (`otio.md`).
- Premiere 26.0.1+ (Feb 2026): File → Import → `cues.otio` (or Media Browser) → a sequence
  with the audio tracks. Copy its tracks into the edit at 00:00 (or nest).
- Premiere ≤ 25: `otioconvert -i cues.otio -o cues.xml` → File → Import → `cues.xml` (FCP7 XML).
- Known OTIO gaps: clip names may not survive; check sequence settings (fps, audio 48 kHz).

## Scripted path

UXP (Premiere 25.x+, the current API) or ExtendScript (legacy, being retired — use only if
UXP is unavailable). ExtendScript sketch (runs from a CEP panel or VS Code ExtendScript
debugger):

```js
var seq = app.project.activeSequence;
app.project.importFiles([cuePath], true, app.project.rootItem, false);
var item = app.project.rootItem.children[app.project.rootItem.children.numItems - 1];
item.setInPoint(srcIn, 4); item.setOutPoint(srcIn + dur, 4);   // 4 = audio
seq.audioTracks[trackIdx].overwriteClip(item, startSeconds);   // startSeconds from otio.md rule
var m = seq.markers.createMarker(momentT); m.name = "m12"; m.comments = "door slam";
```

UXP equivalent: `ppro.Project.getActiveProject()`, `project.importFiles([...])`,
`SequenceEditor.getEditor(sequence).createOverwriteItemAction(projectItem, ppro.TickTime.createWithSeconds(t), vIdx, aIdx)`
executed inside `project.executeTransaction(...)`. Check the UXP API reference for your version.

## Gain, fades, buses

- Bake gain/fades/pitch (robust). By hand: Effect Controls → Volume → Level (dB);
  Constant Power crossfade (Shift+Cmd/Ctrl+D) for fades; Clip → Audio Gain for gain.
- Buses: Audio Track Mixer → create submixes `DX`, `MUSIC`, `SFX`, `AMB`; route each track's
  output; or tag clips in Essential Sound (Dialogue/Music/SFX/Ambience).
- Ducking: Essential Sound → Music → Ducking (against Dialogue): set depth from
  `buses[].duck.depth_db`, Fades ≈ release. Or Generate keyframes and inspect.
- Loudness: Effects → Loudness Radar, or export and run `scripts/se.py loudness`.
