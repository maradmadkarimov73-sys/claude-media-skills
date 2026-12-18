> Read when: delivering a cue sheet into Audiokinetic Wwise — creating sounds/events from cues via WAAPI.

# Wwise

Wwise has no linear timeline for SFX: placement in time is done by the game (an event
posted at `start`) or by an engine timeline (Unreal Sequencer **AkAudioEvent track**,
Unity Timeline **Wwise track**). So: build one Sound + one Play event per cue in Wwise,
then place the *events* with `unreal.md` / `unity.md` at the derived times.

## WAAPI (Wwise Authoring API, JSON over WAMP/HTTP; Wwise 2023.1/2024.1/2025.1)

Enable: Project → User Preferences → Enable Wwise Authoring API (port 8080 HTTP, 8081 WAMP).

```python
# pip install waapi-client
from waapi import WaapiClient
with WaapiClient() as w:
    w.call("ak.wwise.core.audio.import", {
        "importOperation": "useExisting",
        "default": {"importLanguage": "SFX"},
        "imports": [{"audioFile": c["path"],
                     "objectPath": f"\\Actor-Mixer Hierarchy\\Default Work Unit\\<Actor-Mixer>SoundExpert\\<Sound SFX>{c['id']}"}
                    for c in cues]})
    for c in cues:
        snd = f"\\Actor-Mixer Hierarchy\\Default Work Unit\\SoundExpert\\{c['id']}"
        w.call("ak.wwise.core.object.setProperty", {"object": snd, "property": "Volume", "value": c["gainDb"]})
        w.call("ak.wwise.core.object.create", {
            "parent": "\\Events\\Default Work Unit", "type": "Event", "name": f"Play_{c['id']}",
            "onNameConflict": "merge",
            "children": [{"name": "", "type": "Action", "@ActionType": 1, "@Target": snd}]})
```

- Recent Wwise versions (2024.1+) rename the Actor-Mixer Hierarchy to **Containers**; WAAPI paths
  may need `\\Containers\\…` — read one existing object's `path` with `ak.wwise.core.object.get`
  first and follow it.
- Head trim: Sound → Source Editor trim (or bake). Fades: Source Editor fade-in/out (or bake).
- Variation: put variation files in a **Random Container** with Pitch randomizer ±100–300
  cents and Volume ±2 dB; the event targets the container.

## Buses, ducking, loudness

- Master-Mixer Hierarchy: Audio Buses `DX`, `Music`, `SFX`, `AMB`; set each Sound's
  Output Bus (property `OutputBus` via WAAPI) by `cue.bus`; bus Volume = `buses[].gain_db`.
- Ducking: on `DX` bus → Auto-ducking list → add `Music` with Volume `duck.depth_db`,
  Fade out = attack, Fade in = release.
- Loudness: Loudness Meter in the Mixer/Profiler (Integrated, Momentary, True Peak), or
  record from the game and run `scripts/se.py loudness`.
