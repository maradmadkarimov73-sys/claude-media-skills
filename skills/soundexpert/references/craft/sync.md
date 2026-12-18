> Read when: deciding exactly where a sound lands relative to the frame, or checking whether something "feels late".

# Sync — tolerances, standards and the frame-offset rules

## 1. Frame durations

| fps | ms per frame | ½ frame |
|-----|--------------|---------|
| 23.976 / 24 | 41.7 | 20.9 |
| 25 | 40.0 | 20.0 |
| 29.97 / 30 | 33.4 | 16.7 |
| 50 | 20.0 | 10.0 |
| 59.94 / 60 | 16.7 | 8.3 |

`offset_ms` in the cue sheet is in milliseconds so it survives fps changes.
Convert: `offset_ms = frames × 1000 / fps`.

## 2. What the evidence says

| Source | Audio early (lead) | Audio late (lag) | Meaning |
|--------|--------------------|------------------|---------|
| Dixon & Spitz 1980, hammer on peg | ~75 ms | ~188 ms | thresholds where *untrained* viewers notice, impact event |
| Dixon & Spitz 1980, speech | ~131 ms | ~258 ms | speech tolerates more |
| ITU-R BT.1359-1 (1998), detectability | ~45 ms | ~125 ms | broadcast viewers detect |
| ITU-R BT.1359-1, acceptability | ~90 ms | ~185 ms | viewers object |
| EBU R37 (2007), broadcast chain target | 40 ms | 60 ms | end-to-end tolerance |
| ATSC IS-191 (2003) | 15 ms | 45 ms | DTV chain target |
| Film editing practice | ½ frame (~21 ms at 24 fps) | ½ frame | trained editors hear it |
| van Wassenhove et al. 2007, AV speech | — | — | integration window ~200 ms, asymmetric: wider when vision leads |

Two robust findings:

1. **Asymmetry.** People tolerate sound arriving *late* more than *early* —
   because in nature light arrives first (sound travels ~3 ms per metre; an
   event 10 m away is heard ~30 ms late).
2. **Transient content tightens tolerance.** Sharp impacts and clicks are
   judged far more strictly than speech or soft textures.

## 3. Why the rule is still "lead slightly, never lag"

The perceptual asymmetry would suggest lagging is safer. In practice it is
not, because every delivery chain adds its own error, mostly *video delay*
(TV processing, streaming players, projector processing) — or audio delay
(Bluetooth, room distance in cinemas: ~50 ms at 15–20 m). Your placement is one term in a sum you do
not control. Editors therefore place hard transients **on the frame or up
to one frame early**, leaving the chain's error to fall inside the generous
lag tolerance rather than add to a lag already present. Bluetooth
headphones add 100–300 ms audio lag on many devices: another reason not to
start late.

## 4. The frame-offset rules

| Sound type | Rule | `offset_ms` |
|------------|------|-------------|
| Hard transient (impact, click, pop, slam) | onset on contact/first-visible frame, or ≤ 1 frame early | 0 to −20 (≤ 30 fps); 0 to −17 (60 fps) |
| UI feedback in a screen recording | on the visual state-change frame | 0 to −10 |
| Whoosh / pass-by | loudness peak on fastest or closest frame | 0; −1 to −2 f for whip pans and cuts |
| Riser / build / reverse swell | top (or cut-off) exactly on target frame | 0 (the *end* is the sync point) |
| Pre-hit silence | sound stops 6–15 f before hero | −250…−600 for the drop |
| Footsteps / foley contact | heel contact frame | 0 to −1 f |
| Ambience / bed change | before or at the cut | −300…−2000 (prelap) or 0 |
| Music hit / stinger | on frame; if music grid and picture differ by ≤ 1 f, grid wins; > 2 f, picture wins (or move the music) | 0 |
| Dialogue (if you place it) | lip-sync: sound ≤ 1 f early, ≤ 1 f late | −40…+40 |
| Distant event (explosion far away) | may lag on purpose for realism: 3 ms per metre, cap ~300 ms | + (deliberate only) |

**Never** let a hard transient lag > ½ frame (≈ 20 ms) unless the lag is the
point (distance, comedic delayed reaction).

## 5. Finding the sync point inside a file

- **Impacts, clicks**: first strong onset (`se.py onsets`, take the onset
  with the largest energy jump; check the 5 ms before it is near-silent).
- **Whooshes**: the loudness peak, not the start. Find the 10–50 ms window
  of maximum RMS.
- **Risers / reverse cymbals**: the peak or the cut-off at the end.
- **Musical hits with pre-delay** (flams, grace notes, reverse lead-ins):
  the main downbeat transient, not the first audible sample.
- **Generated audio**: generators often add 20–200 ms of silence or a soft
  pre-attack; always measure, never assume `sync_point_s = 0`.

## 6. Diagnosing "it feels off"

| Symptom | Likely cause | Fix |
|---------|--------------|-----|
| Hit feels mushy/late | transient lags or body masks transient | move −1 f; raise transient layer 2–4 dB |
| Hit feels early/"anticipated" | > 2 f lead, or whoosh-in too loud | move later; shorten pre-element |
| Two hits heard | layers 15–40 ms apart (flam) | re-align to < 10 ms |
| Sync fine soloed, off in mix | masking of transient by music | carve 2–5 kHz in music at the hit; transient +3 dB |
| Whole track drifts | fps mismatch (29.97 vs 30) or VFR source | conform: re-read fps, recompute `t`; convert VFR to CFR |
| Off only on one device | playback chain latency (Bluetooth, TV) | not your mix; test on wired/speaker |

Sources: Dixon & Spitz, *Perception* 9 (1980); ITU-R BT.1359-1 (1998); EBU
R37 (2007); ATSC IS-191 (2003); van Wassenhove, Grant & Poeppel,
*Neuropsychologia* 45 (2007). Detail in `research/craft.md`.
