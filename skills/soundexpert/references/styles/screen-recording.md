---
id: screen-recording
name: Screen recording and desktop demo
family: interface
---

> Read when: the picture is a desktop or phone screen capture — tutorials, SaaS and product walkthroughs, auto-zoom demo edits, coding videos, changelog videos, bug reports, app store previews.

## Feel
Clear, crisp, quietly tactile: the viewer feels each click land and always
knows what just happened. Sound guides attention; it never decorates.
Differs from `ui-product` (a designed app sound set) by working *over a
recording*: real cursors, real typing, edit-driven zooms.

## Dials
| Dial            | Value |
|-----------------|-------|
| Density         | 0–1 / 3–8 / 0–3 cues per 10 s |
| Realism         | physical for input (clicks, keys), tonal for results; one family each |
| Sync tightness  | 0 to −1 frame on the UI's reaction frame (not cursor arrival) |
| Music relation  | light bed under VO, ducked 8–12 dB; or no music |
| Silence         | cursor travel, hovers, scrolling text: silent |
| Loudness        | youtube (≈ −14 LUFS); VO-led: dialogue −16 to −18 LUFS short-term over the bed |

## Palette
UIClick, CMPTKey, UIMvmt, UIAlert (rare), MECHClik, soft `WHSH` for zooms.
Synth: `click`, `key`, `scroll`, `drag`, `resize`, `snap`, `toggle`, `tick`,
`whoosh` (zoom swells). Families: `families/ui-interaction.md`,
`families/desktop-gestures.md`.
Never: a whoosh per cursor move, sounds on hover, constant typing at
sped-up rates, harsh beeps, reverb.

## Moment → treatment
| Moment kind | Default treatment | Alternative |
|-------------|-------------------|-------------|
| ui (click) | `literal` microswitch click on the press frame | `minimal` soft tick |
| ui (result: saved, sent, deployed) | `musical` 2-note rise on the confirmation frame | `minimal` click only |
| move (drag & drop) | grab tick + speed texture + drop thunk | drop only |
| move (resize) | pitch-tracks-size texture + detents | silence + release tick |
| transform (auto-zoom in/out) | `abstract` soft swell, peak at fastest zoom | silence when zooms are < 2 s apart |
| text (typing at 1×) | `literal` key per character, round-robin ≥ 6 | silence + enter |
| beat (aha, feature reveal) | `musical` hero chime ≤ 1 s, once per 30 s | `anticipation` short swell |
| cut (scene / app switch) | silence or one swish panned with direction | — |

## Signature moves
1. **Click on reaction**: sync to the button's pressed/changed frame; the
   recorder's click ring marks it.
2. **Physical in, tonal out**: real-feeling clicks for input, one tuned
   family for results.
3. **Speed-aware typing**: per-key only at real-time speed; texture or
   silence when sped up.
4. **Zoom swells sparingly**: ≤ 1 per 3 s, 10–14 dB under the clicks.
5. **Hero result once**: the payoff (deploy succeeded, inbox zero) gets
   the only musical gesture longer than 300 ms.

## Don'ts
- Keeping the noisy real mouse/keyboard audio from the recording mic.
- Clicks on cursor arrival instead of UI reaction (reads 2–6 frames early).
- A sound for every animated UI element.
- Clicks louder than the voice-over.

## Sources
`families/ui-interaction.md`, `families/desktop-gestures.md` ·
`styles/ui-product.md` (levels, tonal semantics).
