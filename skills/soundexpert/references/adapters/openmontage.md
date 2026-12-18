> Read when: the video is being made with OpenMontage (an agentic video pipeline run inside a coding assistant).

# OpenMontage

OpenMontage (github.com/calesthio/OpenMontage, AGPL-3.0) turns a coding
assistant into a video production pipeline: proposal, script, scene plan,
assets and render, with an approval gate before the final render. It runs in
the same agent that reads this skill, so the two combine directly.

## Where SoundExpert fits

| OpenMontage stage | SoundExpert does |
|---|---|
| Proposal or script | **Brief**: pick the style and platform; note where the story needs silence. |
| Scene plan | Rough **Spot**: list hero moments per scene, with their weight. |
| Assets | **Source**: find or generate the sounds and record licences in the cue sheet. |
| First render (before the approval gate) | Real **Spot** on the rendered file (`se.py hits`), then **Build** and **Level**. |
| Final render | Mux: `se.py mix cues.json -o mix.wav --mux final.mp4`. Then **Review**. |

## Rules

- Spot on a rendered cut, never on the scene plan alone. Generated shots
  change timing, and sounds placed on planned times land late or early.
- If OpenMontage adds its own music or narration, give them the `music` and
  `dx` buses in the cue sheet (`anchor.t`, `file`, `status: placed`), so
  leveling and ducking treat the whole soundtrack as one mix.
- Keep `soundexpert.cues.json` in the project folder next to the pipeline's
  files, so a re-cut re-runs from the same plan.
- Licence: OpenMontage's AGPL covers its code, not the audio you make. Sounds
  keep their own licences; check them as usual.

Sources: OpenMontage README and docs (checked 2026-12-08).
