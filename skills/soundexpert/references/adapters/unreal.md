> Read when: a cue sheet must play in Unreal Engine 5 — a Level Sequence (cinematic) or gameplay-triggered sounds.

# Unreal Engine 5

## Cinematic: Level Sequence (editor Python)

Enable the **Python Editor Script Plugin**; run from the Output Log (Python) or
`File → Execute Python Script`.

```python
import unreal
# 1. import WAVs (48 kHz/24-bit WAV → SoundWave assets)
tasks = []
for path in wav_paths:
    t = unreal.AssetImportTask(); t.filename = path; t.destination_path = "/Game/Audio/SE"
    t.automated = True; t.save = True; t.replace_existing = True; tasks.append(t)
unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks(tasks)

# 2. place on a sequence
seq = unreal.load_asset("/Game/Cinematics/Intro")            # LevelSequence
for c in placed:                                               # start, srcIn, dur, asset, gainDb (otio.md rule)
    track = seq.add_track(unreal.MovieSceneAudioTrack)       # UE 5.0–5.3: add_master_track
    track.set_display_name(c["id"])
    sec = track.add_section()
    sec.set_sound(unreal.load_asset(c["asset"]))
    sec.set_start_frame_seconds(c["start"])                  # display-rate frames handled for you
    sec.set_end_frame_seconds(c["start"] + c["dur"])
    # head trim (trim.in_s): MovieSceneAudioSection.set_start_offset — argument type differs by
    # version (check the Python API page); or bake the trim into the file (otio.md step 1)
unreal.EditorAssetLibrary.save_loaded_asset(seq)
```

- One track per cue is simplest (Sequencer handles many); or one track per overlap layer.
- Older reports of `add_section()` crashing on audio tracks were UE4-era; if it crashes,
  add the track/section in the UI once and script only `set_sound` / ranges.
- Sequencer is frame-based at the display rate, but the tick resolution is far finer —
  sub-frame starts are kept.
- Volume/pitch: the section's **Volume** and **Pitch Multiplier** curves (Sequencer UI,
  keyable) — or bake. Fades: keyframe Volume 0→1 at the section edges.

## Gameplay / runtime

- `UGameplayStatics::PlaySound2D(this, Sound, VolumeMultiplier, PitchMultiplier, StartTime)`
  for UI; `SpawnSoundAtLocation` for 3D. For sample-accurate musical sync use
  **Quartz** (`UQuartzSubsystem`, clock + `PlayQuantized`).
- Variation: **MetaSound Source** with a random wave player + pitch randomisation
  (±1–3 st) per trigger instead of one fixed wave.

## Buses, ducking, loudness

- **Sound Classes** `DX`, `Music`, `SFX`, `AMB` (assign on each SoundWave) + **Sound Class
  Mix** for bus gains; or **Submixes** for effects per bus.
- Ducking: Sound Class Mix activated on dialogue, or a Submix with a **Sidechain
  Compressor** keyed from DX; depth/attack/release from `buses[].duck`.
- Loudness: render the sequence with Movie Render Queue's **.wav Audio** output, then
  `scripts/se.py loudness`.
