> Read when: the sound design goes into AtomCut (the in-app agent, or any agent linked through the AtomCut MCP bridge).

# AtomCut adapter

AtomCut applies a whole cue sheet in one call and reads one back. The app
keeps the cue sheet's ids on the layers it places, so you can revise the sheet
and apply it again: it moves and re-levels the same layers instead of adding
copies. Each request is one undo step for the user.

## The loop in AtomCut

| Stage  | Verb(s) |
|--------|---------|
| Brief  | `memory_read` (index), then `memory_read {section:"Sound"}`: this is the taste profile. `doc_overview` gives comp size, fps and length. |
| Spot   | `view_frames` around candidate moments; `layers_list` / `keyframes_inspect` give the exact ms of a key. In AtomCut a moment is usually a keyframe, so read its time instead of estimating it from pixels. |
| Source | `sounds_list {query}` (synth packs, project, device, online CC0 library) → use its id as `file`. `generate_sound {prompt, durationS, loop}` / `generate_music` → use the returned `assetId`. Local files: `media_import {localPath}` first → `assetId`. |
| Build  | `audio_analyze {id: assetId}`: `onsets` (ms, in the file) give the transient, so `sync_point_s = onset/1000`. Then `sounds_apply {sheet}`. |
| Level  | Bus faders and ducking come from `buses` in the sheet; fine-tune with `sound_category`. Leave the comp's leveler on. |
| Review | `export_render {format:"audio"}` reports integrated LUFS and peak dBFS of the mix it encoded. `sounds_sheet` gives back what is on the timeline as a cue sheet. |
| Learn  | `memory_append {section:"Sound", note, evidence}`; see `learn/learning.md`. |

## `sounds_apply {sheet, comp?, offsetMs?}`

`sheet` is the cue sheet as an object or JSON text, validated against
`schemas/cue-sheet.schema.json` (strict: unknown keys are refused, anchors must
resolve, ids must be unique). `comp` defaults to the focused comp; `offsetMs`
shifts the whole sheet when its time 0 is not the comp's.

What `file` may be:

| `file` | Means |
|--------|-------|
| `pack:pop` (`mechanical`, `thock`, `soft`, `vintage`, `digital`, `marimba`, `kalimba`, `glass`, `pluck`, `wood`) | a built-in synth sound |
| an asset id (`asset_…`), or `asset:<id>` | a sound already in the project (import, generation) |
| a `sounds_list` id (`online:…`, `asset:…` from this device) | fetched once and stored in the project |
| `https://…` | imported into the project's "Sound design" folder |
| `attachment:<id>` | a file the user dropped in the chat |
| a path on disk | **refused**: run `media_import {localPath}` first and use its `assetId` |

How each field lands:

| Cue sheet | AtomCut |
|-----------|---------|
| derived time | the sync point lands on `t`; the layer starts at `t − (sync_point_s − trim.in_s)`, in ms, with no frame snapping (sound plays on samples) |
| start before 0 | the head is trimmed so the sync point still lands on time |
| `trim.in_s` / `trim.out_s` | `trimInMs`; length = out − in |
| `duration_s` | layer length; a file shorter than that loops |
| none of the above | the file's own length (synth packs: 0.5 s) |
| `gain_db` | layer gain, clamped to +12 dB |
| `fade_in_ms` / `fade_out_ms` | edge fades |
| `pitch_semitones` | pitch, ±24 |
| `pan` | a Stereo audio effect on the layer |
| `bus` (or the role's default) | category: `dx`→Dialogue `voice`, `music`→`music`, `sfx`→Effects `sfx`, `amb`→`ambience` |
| `license` | stored on the layer as its provenance; `sounds_sheet` returns it |
| `buses[].gain_db` | the category fader |
| `buses[].duck` | ducking rules on that category under each bus in `under` (replaces only rules under those buses) |
| `project.loudness.true_peak_dbtp` | the comp's limiter ceiling |
| status `planned` without a file, `rejected` | skipped, and listed |

Result: `placed` (cue, layer id, start and sync ms, category, `updated` when
a re-run moved an existing layer, `notes` for clamps and trims), `skipped`
(each with a reason), `categories`, and `unsupported`.

## What AtomCut does not do from a sheet (it tells you in `unsupported`)

- `integrated_lufs` has no master target. The comp's leveler aims each
  category at its own loudness (`sound_category {targetLufs}`). Measure the
  export and adjust category faders until it reads on target.
- `lra_lu_max` is not enforced.
- `layer` / `group` are only names; each cue is its own layer. Name the group
  in `intent` if you want it visible in the timeline.
- `query.generate` is not run. Generate first, then put the `assetId` in `file`.
- Bus gain and ducking apply to the whole project's category, not only this comp.

## Gotchas

- Units: the cue sheet uses **seconds**; every other AtomCut verb uses **ms**.
  `audio_analyze` onsets are ms in the file; divide by 1000 for `sync_point_s`.
- `sounds_sheet` cannot know a layer's sync point. It reports `sync_point_s`
  equal to the trim-in and `anchor.t` equal to the layer start, so re-applying
  changes nothing. Put the real sync point back before you move cues.
- Sounds that should follow animation exactly (every letter of a type-on, every
  physics hit) belong on the layer's own `sounds` stack, not in a cue sheet:
  they re-sync when the timing changes. Use the cue sheet for designed moments,
  beds and music.
- Mid-session, the user may have nudged a layer. Run `sounds_sheet`, compare it
  with your sheet, and keep their change; it is evidence for the profile.
- The comp's leveler trims every sound toward its category's target. If the
  comp plays a finished mix (a mastered track), switch it off:
  `frame_update {ops:[{op:"set", path:"soundMix.leveler.enabled", value:false}]}`.
