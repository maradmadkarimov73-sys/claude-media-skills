> Read when: designing or placing interface sounds — mouse clicks, button presses, toggles, checkboxes, sliders, steppers, keyboard typing, scroll, notifications, success/error — for an app, a demo, or a screen recording.

# UI interaction

A UI sound is **feedback for a state change**. Each one answers: did it
register, what changed, was it good? Physical metaphors (clicks, detents)
answer "registered"; tuned tones answer "what" and "good/bad".

## 1. Two vocabularies — pick one per piece

| Vocabulary | Sounds | Use for |
|------------|--------|---------|
| **physical** | real or modelled microswitch clicks, key thocks, detents, snaps | screen recordings of real desktops, hardware demos, skeuomorphic UI, ASMR desk setups |
| **tonal** | short tuned ticks and 2–3 note gestures in one timbre family | app product demos, mograph UI, onboarding, brand sound sets |

Mix rule: physical for *input* (the click), tonal for *result* (success
chime) is fine. Two physical families or two tonal timbres is not.

## 2. Input devices (physical vocabulary)

| Input | Anatomy | Numbers | Synth |
|-------|---------|---------|-------|
| mouse click | press (microswitch snap) → release (softer, higher) | press→release 60–120 ms; double-click gap 80–200 ms (OS limit ~500 ms); release −6 to −10 dB | `click` (`-p release_ms=90`) |
| right click | same, slightly different shell resonance | pitch −1 to −2 st vs left | `click -p size=0.7` |
| trackpad click | Force-Touch style: haptic, near silent; a dull 15 ms tick if anything | −12 dB vs mouse | `click -p bright=0.2 -p size=1.2` |
| tap (touch) | no mechanical sound; designed tick or silence | — | `tick` |
| keyboard key | (clicky jacket) · bottom-out on plate · top-out on release | linear "thock" 300–800 Hz case + 1–3 kHz cap; clicky adds 3–6 kHz click 2–4 ms early; release −8 to −14 dB | `key -p switch=linear|tactile|clicky` |
| space / enter | larger cap, stabiliser wire rattle | −2 to −4 st, + rattle 2–8 ms | `key -p key=space` |
| typing | 3–8 keys/s (40–90 WPM ≈ 3.3–7.5 keys/s), bursts and pauses at words | round-robin ≥ 6 files; space and backspace distinct | `key --variations 8` |
| scroll wheel | detent ticks with momentum | 18–24 detents/rev; flick: 15–40 ticks/s decaying | `scroll` |
| stylus | tip taps + paper/glass friction texture following stroke speed | — | `drag -p bright=5000` |

## 3. Controls

| Control | Sound | Sync | Synth |
|---------|-------|------|-------|
| button press | one click on press-down frame; release silent or −10 dB | the frame the button visually depresses | `click` / `tick` |
| primary action (Send, Buy, Save) | click + short result gesture 150–400 ms after (when the result appears) | result on the confirmation frame | `tick` + `toggle` |
| toggle / switch | 2 ticks a fifth apart, up = on, down = off; knob snap | the frame the knob lands | `toggle -p state=on|off` |
| checkbox / radio | single soft tick; checkmark draw: optional 80 ms rising | check appears | `tick -p freq=2200` |
| slider | ticks per step (pitch mapped to value), or a faint continuous texture | each step crossing; nothing when still | `resize -p detents=N` |
| stepper / +/− | tick, +1 st per increment up, −1 st down | each press | `tick` |
| dropdown open/close | soft swish ≤ 120 ms or silence; selection = tick | options appear | `whoosh -p mode=swing -p speed=6 -p duration=0.12` |
| tab switch | silence or a tiny tick | content swap | `tick -p decay_ms=12` |
| text field focus | silence | — | — |
| pull to refresh | stretch tick at threshold, release pop, done chime | threshold frame | `snap` + `tick` |

## 4. Feedback and system sounds (tonal vocabulary)

| Meaning | Shape | Numbers |
|---------|-------|---------|
| success / complete | rising major 3rd or 5th, 2–3 notes | 150–600 ms total; hero version ≤ 1 s |
| error / invalid | falling minor 2nd/3rd or a dull low thunk; never harsh | 150–300 ms; 200–600 Hz fundamental |
| warning | two same notes, neutral | 200–400 ms |
| notification | distinct timbre from input sounds, short chime | 300–800 ms, ≥ 4 dB quieter than an alert |
| send / whoosh out | short rising airy swish | 150–300 ms |
| receive | short falling/landing tick | 100–200 ms |
| delete / trash | crumple or a down-gliding tick | 200–400 ms |
| undo | reversed gesture of the action | ≤ 200 ms |
| loading / progress | silence; at most a soft pulse every 1–2 s; completion = success | — |
| unlock / login | mechanism metaphor: latch release (`latch`) + soft rise | — |

Pitch: keep a family within one key (pick the demo music's key); 1–3 kHz
fundamentals for clarity on phone speakers; nothing below 150 Hz.

## 5. Levels

- In-product: input sounds peak −24 to −18 dBFS, feedback −18 to −12,
  alerts ≤ 6 dB over inputs. They sit under the user's media.
- In a demo video with music: clicks 6–10 dB under the music's momentary
  peaks (felt, not heard); hero success 0–3 dB under. With VO: clicks ≥ 10 dB
  under speech, success between phrases.
- Repetition: same action = same sound; round-robin 3–6 variants (±1 dB,
  ±0.5–1 st) for anything that repeats faster than 1/s (typing, scroll).

## 6. Don'ts

- A sound on hover, focus, or every animation keyframe.
- Harsh 3–5 kHz beeps; sine beeps without envelope (clicks at start/end).
- Different timbres for every control.
- Tails > 300 ms on input sounds (they overlap the next click).
- Success sounds louder than the brand's music sting.

## Sources
Double-click interval defaults (OS settings, ~500 ms max) · typing rates
(WPM × 5 chars / 60) · Material Design "Applying sound to UI" · Shopify
Polaris sound guidelines · keyboard switch acoustics: bottom-out/top-out
model, community measurement practice · `styles/ui-product.md`.
