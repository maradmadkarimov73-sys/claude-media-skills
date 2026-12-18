> Read when: the user wants a full song or a genre-specific instrumental from Suno — `tool: "suno"`.

# Suno (music; checked December 2026)

- **Good at:** complete songs with vocals and lyrics, convincing genre instrumentals,
  stems (Suno Studio), extensions and covers of the user's own material.
- **Bad at:** SFX; frame-exact lengths; predictable structure without bracket tags.
- **Access:** web/app only. **No official public API** — third-party "Suno APIs" wrap
  accounts against Suno's terms; do not use them. Agent workflow = write the prompt, the
  user generates and downloads into `audio/music/`.
- **Max length:** several minutes per song (extend for more). **Loop:** no.
- **Licence (as of the 2025 Warner settlement and 2026 terms):** paid plans → user may use
  output commercially; free plan → non-commercial, and downloads require a paid account
  under the new licensed-model regime. UMG/Sony litigation was still open in 2026 — for
  broadcast or brand clients, ask before using AI songs at all. `terms: "generated"`,
  `note: "Suno <model>, <plan>, <date>"`.
- **Udio:** after its 2025 label deals Udio became a walled-garden remix platform; most
  users cannot download — not a source for this workflow.

## Prompt recipe

Two boxes in Custom mode:

**Style** (≤ ~200 chars, comma list): `genre, sub-genre, era, tempo BPM, key, lead
instruments, vocal type or "instrumental", mood, production words`.
**Lyrics/structure** with bracket tags; for instrumentals use tags only.

```
Style:  instrumental, cinematic synthwave, 1980s, 100 BPM, A minor, analog bass, gated drums, glassy pads, nostalgic, wide
Lyrics: [Intro] [Build] [Drop] [Breakdown] [Outro] [End]
```

| Use | Style line |
|---|---|
| vlog bed | `instrumental, upbeat indie pop, 115 BPM, clean guitar, claps, light synths, happy, sparse, mix leaves space for voice` |
| tech promo | `instrumental, future garage, 130 BPM, soft vocal chops, sub bass, airy pads, sleek, minimal` |
| tension | `instrumental, dark ambient, 70 BPM, low drones, ticking percussion, uneasy, slow build` |
| comedy | `instrumental, quirky pizzicato strings, bassoon, glockenspiel, 120 BPM, playful, cartoon` |
| song | `female vocals, bedroom pop, 90 BPM, warm, lo-fi drums, mellow guitar` + written lyrics |

Ending cleanly: put `[Outro] [Fade Out] [End]`. Then trim to the picture and fade in Build;
cut on a bar line (bar = 240 / BPM seconds).
