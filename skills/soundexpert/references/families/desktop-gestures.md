> Read when: a screen recording or UI animation shows continuous gestures — drag and drop, resize, window open/close/minimise/maximise, snap to grid or edge, reorder lists, cursor travel, canvas pan/zoom, auto-zoom edits.

# Desktop gestures: continuous interaction

Discrete UI (`ui-interaction.md`) is one sound per state change. Gestures
last: they have a **start**, a **continuous middle** that follows the hand,
and an **end** that confirms. Sound the ends; make the middle follow speed,
or leave it silent.

## 1. The gesture model

| Phase | Picture | Sound | Rule |
|-------|---------|-------|------|
| grab | press on an object, object lifts (shadow, scale 1.02–1.05) | pick-up: soft rising tick, 40–60 ms | sync to the lift frame |
| move | object follows the cursor | texture whose density/brightness ∝ cursor speed; silence when still | optional; −12 to −20 dB under the ends |
| hint | drop zone highlights, other items make room | tiny tick per item that moves aside (−10 dB) | only if the picture animates it |
| snap | object jumps the last few px to a grid/edge/slot | snap: rising pull into a click, 25–35 ms | sync to the snap frame |
| drop | release, object settles | drop: soft low thunk + tick; heaviest event | the hero; sync to the settle frame |
| cancel | object springs back home | reverse: whoosh back + softer drop | — |

Speed from the picture: frame-step the cursor; speed = px moved / frame.
Map 0 → silence, fastest → full texture. A texture at constant level while
the cursor pauses is the most common gesture error.

## 2. Gesture catalogue

| Gesture | Design | Synth |
|---------|--------|-------|
| drag & drop (file, card, layer) | grab tick · speed texture · drop thunk | `drag -p duration=<grab→drop s>` (sync = drop) |
| reorder list | grab · items shift: tiny tick each · drop | `drag` + `tick -p decay_ms=10` per shift |
| resize window / box | continuous texture whose pitch tracks size (up = bigger); detents if it snaps | `resize -p direction=grow|shrink -p detents=N` |
| crop / trim handle | ticks per frame/step crossed (like a slider) | `resize -p detents=N -p texture=0.3` |
| window open / maximise | airy swell 150–250 ms ending on the full-size frame | `whoosh -p mode=swing -p speed=8 -p duration=0.22` |
| window close / minimise | short downward swish + soft land in the dock | `whoosh` reversed-feel + `tick` low |
| snap to edge / tile | snap sound at the snap frame | `snap` |
| app switch / spaces swipe | one swish per swipe, peak mid-transition, panned with direction | `whoosh -p mode=swing -p speed=12 -p duration=0.25` |
| canvas pan | silence (constant motion, no meaning) | — |
| zoom in/out (pinch, auto-zoom edits) | soft swell, rising for in, falling for out; peak where zoom is fastest | `whoosh -p mode=swing -p speed=6 -p tone=0.3` |
| marquee select | silence; selection result = one tick | `tick` |
| copy / paste | paste = a small "place" tick when content appears | `tick` |
| screenshot | camera shutter (mechanical metaphor) | `latch` + `click` or library `COMCam` |
| delete / trash | drop into bin: crumple or tin thunk | library `PAPRHndl`, `impact -p material=aluminium` |

## 3. Cursor rules for screen recordings

- **Real cursor clicks** in recordings are usually missing or noisy (mic
  picks up the mouse late). Replace: one designed click per visible click,
  on the frame the UI reacts (button pressed state), not when the cursor
  arrives. Recorders' click highlights (rings) mark the frame.
- **Cursor travel** is silent. Never whoosh the cursor.
- **Smoothed cursors** (post-processed motion) still click on the UI's
  reaction frame.
- **Auto-zoom edits** (the edit zooms into where you click): one soft swell
  per zoom, peak where zoom speed is highest; skip it if zooms are < 2 s
  apart (choose every other, or none).
- **Typing** in recordings: real typing at 3–8 keys/s gets a key per
  visible character only at 1× speed. Sped-up typing (> 10 chars/s) →
  a texture of key sounds at the *played-back* rate capped ~12/s, or
  silence plus one "enter".
- **Sped-up recordings** (×2–×8): keep clicks discrete only on meaningful
  actions (≤ 1 per 0.5 s); everything else silent.

## 4. Levels and density

- Gesture ends: same level as clicks (`ui-interaction.md` §5). Textures
  12–20 dB under the ends; if in doubt, mute the texture.
- Density: ≤ 2 gesture sounds per second of video; prioritise drops and
  results over grabs.
- Stereo: pan subtly (±20 %) with screen position for wide desktops; keep
  clicks centred on phone-sized pictures.

## 5. Don'ts

- Whoosh on every cursor move or every window animation.
- Drag texture running while the hand is still.
- Drop quieter than the grab.
- Real keyboard recordings full of room noise and late clicks.
- Sounding a zoom and a click on the same frame (pick the click).

## Sources
OS interaction conventions (lift scale/shadow, snap, spring-back) ·
`ui-interaction.md` levels and vocabulary · gesture-speed mapping: standard
interactive-audio practice (parameter follows controller velocity).
