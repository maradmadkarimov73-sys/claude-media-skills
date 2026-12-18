> Read when: a cue sheet must play in Unity — a cutscene (Timeline) or runtime-triggered sounds.

# Unity

## Cutscene: Timeline (editor script)

```csharp
// Assets/Editor/SoundExpertImport.cs — Unity 2022.3+/6, com.unity.timeline
using UnityEditor; using UnityEngine; using UnityEngine.Timeline; using UnityEngine.Audio;
public static class SoundExpertImport {
  [MenuItem("Tools/SoundExpert/Import Cues")]
  static void Import() {
    var tl = AssetDatabase.LoadAssetAtPath<TimelineAsset>("Assets/Cutscenes/Intro.playable");
    // Placed = your small JsonUtility loader for the flattened cue list (start, srcIn, dur, file, id, track)
    foreach (var c in Placed.Load("Assets/Audio/SE/soundexpert.placed.json")) {
      var track = Placed.TrackFor(tl, c.track);           // find, or tl.CreateTrack<AudioTrack>(null, "SE " + c.track)
      var clip = AssetDatabase.LoadAssetAtPath<AudioClip>("Assets/Audio/SE/" + c.file);
      var tc = track.CreateClip(clip);                    // TimelineClip
      tc.start = c.start; tc.clipIn = c.srcIn; tc.duration = c.dur; tc.displayName = c.id;
      ((AudioPlayableAsset)tc.asset).loop = false;
      // per-clip gain: bake into the file (otio.md step 1); track gain on the mixer group
    }
    EditorUtility.SetDirty(tl); AssetDatabase.SaveAssets();
  }
}
```

- Timeline time is double seconds → sub-frame placement is fine; no rounding needed.
- Bind each AudioTrack to an AudioSource on the director's GameObject whose
  `outputAudioMixerGroup` is the bus.
- Fades: `tc.easeInDuration` / `tc.easeOutDuration` (seconds) = `fade_in_ms/1000`.

## Runtime: sample-accurate scheduling

```csharp
double t0 = AudioSettings.dspTime + 0.1;                  // schedule ahead
src.clip = clip; src.volume = Mathf.Pow(10f, gainDb / 20f);
src.time = srcIn; src.PlayScheduled(t0 + start);          // start from the placement rule
src.SetScheduledEndTime(t0 + start + dur);
```

Use `PlayScheduled` (DSP clock), never `Invoke`/coroutines, for anything synced to
animation. Variation for repeats: `src.pitch = Mathf.Pow(2, Random.Range(-2f,2f)/12f)`.

## Buses, ducking, loudness

- AudioMixer asset with groups `DX`, `Music`, `SFX`, `AMB` → set group volume to
  `buses[].gain_db` (exposed parameter).
- Ducking: on `Music` add **Duck Volume** effect; on `DX` add **Send** to it. Threshold
  −30 dB, Ratio from depth, Attack/Release from `buses[].duck`.
- Import settings: SFX `Decompress On Load` (short) / ambience+music `Streaming`;
  Force To Mono for point sources; Load In Background for long files.
- Loudness: record the output (Unity Recorder → audio) and run `scripts/se.py loudness`.
  Target per platform: `../mix/`.
