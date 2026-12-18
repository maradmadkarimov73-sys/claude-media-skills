> Read when: a cue sheet must play in Godot 4 — an animated scene or cutscene.

# Godot 4

## Cutscene / animation: AnimationPlayer audio tracks

```gdscript
# tool script or @tool EditorScript: builds an "se_cues" animation from the flattened cue list
@tool
extends EditorScript
func _run():
    var root := get_editor_interface().get_edited_scene_root()
    var ap: AnimationPlayer = root.get_node("AnimationPlayer")
    var anim := Animation.new(); anim.length = 12.0
    var cues = JSON.parse_string(FileAccess.get_file_as_string("res://audio/se/placed.json"))
    var i := 0
    for c in cues:                                    # {id, file, start, srcIn, dur, track}
        var player := "SE%d" % int(c.track)           # one AudioStreamPlayer per overlap track
        if not root.has_node(player):
            var p := AudioStreamPlayer.new(); p.name = player; p.bus = "SFX"
            root.add_child(p); p.owner = root
        var tr := anim.find_track(NodePath(player), Animation.TYPE_AUDIO)
        if tr == -1:
            tr = anim.add_track(Animation.TYPE_AUDIO); anim.track_set_path(tr, NodePath(player))
        var stream: AudioStream = load("res://audio/se/" + c.file)
        var end_off: float = stream.get_length() - (c.srcIn + c.dur)
        anim.audio_track_insert_key(tr, c.start, stream, c.srcIn, max(end_off, 0.0))
    var lib := AnimationLibrary.new(); lib.add_animation("se_cues", anim)
    ap.add_animation_library("se", lib)
```

- Key time is float seconds → sub-frame placement kept.
- Per-key gain: not on audio keys → bake gain/fades, or set `volume_db` on the player
  (per track) — one player per bus keeps that clean.
- Ambience beds longer than the file: import the WAV with **Loop** enabled
  (Import dock → Loop Mode: Forward) and give the key the bed's duration.

## Runtime

- `AudioStreamPlayer.play(from_position)` for UI/2D; `AudioStreamPlayer2D/3D` for
  positional. Variation: `AudioStreamRandomizer` (random pitch ±semitones, random stream).
- Tight sync to music: `AudioServer.get_time_since_last_mix()` and
  `get_output_latency()` to compensate (Godot docs: "Sync the gameplay with audio").

## Buses, ducking, loudness

- Audio bus layout (bottom panel → Audio): `DX`, `Music`, `SFX`, `AMB` → Master;
  `volume_db` per bus = `buses[].gain_db`.
- Ducking: add **Compressor** effect on `Music` with **Sidechain** = `DX`.
- Loudness: add **Record** effect on Master (`AudioEffectRecord`), save WAV,
  then `scripts/se.py loudness`.
