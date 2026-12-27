# claude-media-skills

Claude Code skills for making film-quality 2D animated videos: story, directing, storyboard, animation, color, sound.

## Pipeline

1. **Story & script**: `sw-*` screenwriting skills (structure, scenes, characters)
2. **Directing**: `cinematic-director`, `ai-video-director`
3. **Character & keyframes**: `ai-image-director`
4. **Storyboard & acting**: `h3-storyboard`
5. **Animation / video**: AI video models (Kling, Seedance, Veo, MiniMax H3) guided by the skills above; `remotion-*` and `hyperframes` for titles, motion graphics and assembly
6. **Color**: `color-grading`
7. **Sound**: `soundexpert`, `elevenlabs-*`

## Install

```bash
git clone https://github.com/maradmadkarimov73-sys/claude-media-skills.git
cd claude-media-skills && ./install.sh
```

## What is inside

| Area | Skill | Source | License |
|------|-------|--------|---------|
| 2D animation | `remotion-*` (14 skills, fetched by `install.sh`) | [remotion-dev/skills](https://github.com/remotion-dev/skills) (official) | No license file; not copied here |
| Film directing | `cinematic-director` | [wuwangzhang1216/DirectorSKILL](https://github.com/wuwangzhang1216/DirectorSKILL) | MIT |
| AI video directing | `ai-video-director` | [smixs/visual-skills](https://github.com/smixs/visual-skills), by Serge Shima | CC-BY-4.0 |
| Screenwriting | `sw-*` and others (27 skills) | [jtydhr88/screenwriting-skills](https://github.com/jtydhr88/screenwriting-skills) | MIT |
| Storyboard & acting | `h3-storyboard` | [phileiny/h3-storyboard-skill](https://github.com/phileiny/h3-storyboard-skill) | MIT |
| Keyframes & characters | `ai-image-director` | [smixs/visual-skills](https://github.com/smixs/visual-skills), by Serge Shima | CC-BY-4.0 |
| Video editing & assembly | `hyperframes`, `media-use`, `style-sampling` and others | [heygen-com/hyperframes](https://github.com/heygen-com/hyperframes) | Apache-2.0 |
| Color grading | `color-grading` | [kajisho5/color-grading-skill](https://github.com/kajisho5/color-grading-skill) | MIT |
| Sound design | `soundexpert` | [atomcut/soundexpert](https://github.com/atomcut/soundexpert) | MIT |
| Voice, SFX, music | `elevenlabs-*` (14 skills) | [elevenlabs/skills](https://github.com/elevenlabs/skills) (official) | MIT |
| Instagram competitor recon | `instagram-razvedka` | Written for this repo | None stated |

Original license texts are in `licenses/`. ElevenLabs skills need an ElevenLabs API key; Remotion needs Node.js.
