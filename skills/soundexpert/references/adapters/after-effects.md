> Read when: applying a cue sheet in Adobe After Effects (motion graphics comps).

# After Effects

No timeline interchange for audio → ExtendScript (File → Scripts → Run Script File, `.jsx`).
AE places layers at sub-frame times and keeps audio sample-accurate on render.

```js
// cues = [{id, path, start, srcIn, dur, gainDb, fadeIn, fadeOut}]  (start from otio.md rule)
app.beginUndoGroup("SoundExpert cues");
var comp = app.project.activeItem;                       // the comp to sound
for (var i = 0; i < cues.length; i++) {
  var c = cues[i];
  var item = app.project.importFile(new ImportOptions(new File(c.path)));
  var L = comp.layers.add(item);
  L.name = c.id;
  L.startTime = c.start - c.srcIn;                       // layer time 0 = file start
  L.inPoint = c.start; L.outPoint = c.start + c.dur;
  var lv = L.property("ADBE Audio Group").property("ADBE Audio Levels");   // [L, R] dB
  if (c.fadeIn)  { lv.setValueAtTime(c.start, [-48, -48]); lv.setValueAtTime(c.start + c.fadeIn/1000, [c.gainDb, c.gainDb]); }
  else lv.setValue([c.gainDb, c.gainDb]);
  if (c.fadeOut) { lv.setValueAtTime(L.outPoint - c.fadeOut/1000, [c.gainDb, c.gainDb]); lv.setValueAtTime(L.outPoint, [-48, -48]); }
}
// moments as comp markers
comp.markerProperty.setValueAtTime(momentT, new MarkerValue("m12 door slam"));
app.endUndoGroup();
```

- Read the cue sheet with `$.evalFile` on a `.js` that assigns it, or parse JSON with a
  JSON polyfill (ExtendScript is ES3). Generate the `cues` array from Python instead.
- Use `L.startTime` math for an offset sync point: the file's sync instant lands on
  `moment.t` when `startTime = moment.t − sync_point_s` (trim included above).
- Buses/ducking/loudness: AE has no mixer. Keep AE for placement preview; for delivery,
  export the comp's audio (or render with `scripts/se.py mix`) and mix in an NLE/DAW.
- Pitch: bake (`otio.md` step 1); AE's Stretch changes duration and pitch together.
- Many short layers: pre-compose per role (`SFX`, `AMB`) and set levels on the precomp.
