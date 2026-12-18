---
id: ui-product
name: UI and product interface
family: interface
---

> Read when: the brief matches app product demos, designed interface sound sets, or sounds for a real UI (for desktop/phone captures read `screen-recording.md`).

## Feel
Precise, quiet, consistent: sound confirms an action and never draws
attention to itself. References: Material Design sound, iOS/macOS system
sounds, fintech and productivity app demos.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 0–1 / 3–6 / 0–2 cues per 10 s |
| Realism         | stylised — soft physical clicks or tuned abstract tones |
| Sync tightness  | 0 to −10 ms on the state-change frame |
| Music relation  | supports or absent; UI tones in the music's key when music exists |
| Silence         | most interactions silent; sound only meaningful state changes |
| Loudness        | video: youtube (≈ −14 LUFS); in-product: sounds peak ≈ −18…−12 dBFS, well below media |

## Palette
UIClick, UIBeep (soft), UIAlert (rare), UIData, UIMvmt, MECHSwtch (tiny),
MUSCChim / MUSCPluck / MUSCKeyd (tuned 1–3-note gestures), BEEPAppl.
Durations: clicks 20–120 ms, confirms 150–400 ms, success hero ≤ 1 s.
Never: a blip on every animation keyframe, constant synth beds, whooshes on every screen change, harsh 3–5 kHz beeps, sub energy,
reverb tails > 300 ms, comic sounds.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| ui (tap, toggle) | `minimal` soft click | `musical` single tone |
| ui (success) | `musical` rising 2–3-note (major 3rd/5th) | `minimal` click + shimmer |
| ui (error) | `musical` falling or minor 2-note, low-mid | `minimal` dull thunk |
| ui (notification) | `musical` short chime, distinct timbre | silence (visual only) |
| appear (panel, sheet) | silence | `abstract` faint swish ≤ 150 ms |
| move (scroll, swipe) | silence | tick per detent for pickers |
| text (typing) | `literal` soft key ticks, round-robin 5+ | silence |
| beat (feature reveal) | `musical` hero chime | `anticipation` short swell |

## Signature moves
1. **One family**: all sounds share one timbre (e.g. marimba-glass); meaning
   is coded by pitch direction and note count, not by different instruments.
2. **Up = good, down = bad**: success rises, error falls, neutral is one note.
3. **Semantic consistency**: the same action always plays the same sound
   (vary only gain ±1 dB and file round-robin for high-frequency actions).
4. **Hero once**: the celebratory sound only for completion (inbox zero,
   payment done), ≤ 1 per 30 s of demo.
5. **Cursor ≠ click**: sync to the visual state change, 0–10 ms early.

## Don'ts
- Sounding every hover and scroll.
- Different timbres for each action (incoherent system).
- Alerts louder than 6 dB above clicks.
- Musical UI tones out of key with demo music.
- Long tails that overlap the next click.

## Sources
Material Design "Applying sound to UI"; Shopify Polaris sounds (≤ 250 ms / ≤ 1 s); Overwatch "Pavlovian response". See research/craft.md.
