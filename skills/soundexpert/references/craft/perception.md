> Read when: a sound is inaudible, muddy, too loud, oddly placed, or not "felt" — and you need the hearing fact that explains it.

# Perception — psychoacoustics that change decisions

## 1. Frequency: what the ear hears and the speaker plays

- **Equal-loudness (ISO 226:2003).** The ear is most sensitive at
  2–5 kHz; at normal listening levels a 50 Hz tone needs ~20–30 dB more SPL
  than 3 kHz to sound equally loud. Sensitivity differences shrink at loud
  levels.
  → Do: quiet playback (phone, late-night TV) kills low end first. Judge
  balance at the platform's real level; carry weight with 100–400 Hz
  harmonics, not sub alone.
- **Device bands** (typical usable output): phone speaker ≈ 300 Hz–16 kHz
  (little below 200 Hz); laptop ≈ 150 Hz+; earbuds ≈ 30 Hz+; TV ≈ 80 Hz+;
  cinema ≈ 20 Hz+ with LFE.
  → Do: phone-first designs put identity in 1–6 kHz and weight in
  150–400 Hz.
- **Missing fundamental.** The brain infers a low pitch from its harmonics
  (e.g. 200, 300, 400 Hz imply 100 Hz).
  → Do: saturate/distort subs lightly so small speakers imply them.
- **Sharpness/fatigue.** Energy at 2–5 kHz is loudest per dB and most
  fatiguing; repeated UI ticks there tire listeners within minutes.
  → Do: keep repeated sounds short (≤ 100 ms), soft-edged, or roll off
  above 6–8 kHz.

## 2. Masking: why your sound disappeared

- **Simultaneous masking.** A louder sound hides quieter sounds near its
  frequency (within the same *critical band*, ~1/3 octave above 500 Hz,
  ~100 Hz wide below). Masking spreads upward in frequency more than
  downward: low sounds mask higher ones more than the reverse.
  → Do: slot layers into different bands (05-build §2). If a sound vanishes
  under music, move it up an octave or cut the music at that band 3–6 dB —
  raising the sound's level is the last resort.
- **Forward masking.** A loud sound reduces sensitivity for up to ~200 ms
  after it ends (strongest in the first 20–50 ms).
  → Do: a soft detail right after a big hit is wasted; put it before the hit
  or ≥ 200 ms after.
- **Backward masking.** A loud sound can mask a soft one that *precedes* it
  by up to ~20 ms.
  → Do: transient layers placed < 20 ms before a louder body vanish; align
  them, don't lead the body.
- **Informational masking.** Two speech-like or similar-sounding streams
  confuse each other even without spectral overlap (Murch's encoded clash).
  → Do: no talky/voice-like SFX under VO.

## 3. Time: how the ear groups and judges events

- **Temporal integration of loudness.** Loudness grows with duration up to
  ~100–200 ms, then plateaus. A 10 ms click sounds ~10 dB quieter than the
  same peak held 200 ms.
  → Do: to make a short sound "bigger" without more peak level, lengthen the
  body to 100–200 ms (tail, saturation). Peak meters lie for short sounds;
  use momentary loudness (400 ms) for judgement.
- **Fusion window.** Onsets < ~5 ms apart fuse into one sound; 5–30 ms
  apart give a thicker single event or audible flam depending on spectra;
  > ~30–50 ms reads as two events.
  → Do: layer offsets 0–10 ms; never 15–40 ms by accident.
- **Precedence (Haas) effect.** The first-arriving copy of a sound sets its
  perceived location; copies 1–30 ms later (up to ~40 ms for speech/music)
  add loudness and space without a separate echo.
  → Do: short delays (10–30 ms) widen without moving the source; > 40 ms
  becomes an audible echo.
- **Streaming.** Fast sequences split into streams by pitch/timbre
  (Bregman); similar sounds group into one rhythm.
  → Do: a series of pops at the same pitch reads as one rhythm; to make each
  item distinct, step pitch.

## 4. Space and direction

- Localisation is best in front, worst for up/down and behind on stereo.
  Brightness (high-frequency content) reads as *near*; dull/reverberant
  reads as *far*. Direct-to-reverb ratio is the strongest distance cue.
  → Do: `perspective`: distance = −6 dB per doubling (free field), roll off
  highs above 4–8 kHz, raise reverb share.
- Size: low pitch, long decay, slow attack → large; high pitch, short,
  sharp → small (Sonnenschein; consistent with physics of resonance).
  → Do: scale a source's pitch with on-screen size; giant robot −5…−12 st.

## 5. Cross-modal effects (sound changes what is seen)

- **Synchresis / ventriloquism.** A sound is heard *at* the visual event
  synced with it, regardless of speaker position.
  → Do: sync carries localisation; extreme panning is rarely needed.
- **Bounce/stream illusion (Sekuler 1997).** Two discs crossing look like
  they *bounce* if a click plays at the crossing.
  → Do: sound decides ambiguous physics — a click makes contact real.
- **Sound-induced flash illusion (Shams 2000).** One flash with two beeps is
  seen as two flashes.
  → Do: sound can add perceived events (stutter-steps, multiple hits on one
  frame); conversely, one sound for many fast events makes them one event.
- **Auditory driving of visual rhythm.** Audio rhythm dominates perceived
  timing of visual flicker; picture reads as "on the beat" if sound is.
  → Do: rhythmic treatment can rescue slightly off-beat edits (±1–2 f).
- **Sound shapes perceived speed, weight and quality.** Lower, longer
  impacts make objects look heavier; brighter, faster whooshes make motion
  look quicker. Product research ties food crunch to perceived freshness
  (Zampini & Spence 2004).
  → Do: tune weight and brightness to what the picture should *appear*.

## 6. Loudness and attention

- The ear judges level relative to the previous 0.5–3 s (adaptation).
  Contrast, not absolute dB, makes a hit big (`silence-and-dynamics.md`).
- Sudden onsets capture attention involuntarily (orienting response);
  repeated ones habituate within a few repetitions.
  → Do: reserve the sharpest onsets for heroes; vary or soften repeats.
- Startle: very fast, loud onsets (> ~20 dB above recent level in < 10 ms)
  trigger a physical startle — jump-scares; use deliberately, never in UI.

Sources: ISO 226:2003; B.C.J. Moore, *An Introduction to the Psychology of
Hearing* (6th ed.); Zwicker & Fastl, *Psychoacoustics*; Litovsky et al.
1999 (precedence); A. Bregman, *Auditory Scene Analysis* (1990); Sekuler,
Sekuler & Lau, *Nature* 1997; Shams, Kamitani & Shimojo, *Nature* 2000;
Zampini & Spence 2004. Detail in `research/craft.md`.
