> Read when: choosing a style at Brief — scan this table only, then open the one file you pick.

# Style registry

Pick by **form + tone + picture realism** (`method/01-brief.md` §3). Name a
base style in `project.style`; note ≤ 2 overrides in `notes`. A user's own
style (promoted from a taste profile) lives here as `<handle>.md`, family
`personal`.

| id | family | Use when |
|----|--------|----------|
| `motion-graphics` | motion-graphics | animated shapes, type, icons, brand films, title sequences |
| `corporate-explainer` | motion-graphics | VO-led explainers, onboarding, infographics — clarity over flair |
| `lofi-minimal` | motion-graphics | calm, cosy, aesthetic, minimalist moods; few soft sounds |
| `ui-product` | interface | app product demos, designed UI sound sets, in-product sounds |
| `screen-recording` | interface | desktop/phone captures: tutorials, SaaS walkthroughs, auto-zoom demos, coding videos |
| `cinematic-trailer` | film | trailers, teasers, promos: risers, drops, hits, escalation |
| `cinematic-drama` | film | live-action narrative; invisible, believable, ambience-led |
| `horror-tension` | film | horror, thriller, suspense: drones, off-screen, scares |
| `industrial-grit` | film | factories, heavy machinery, dystopian or broken industrial worlds |
| `sci-fi` | film | spaceships, robots, holograms, HUDs, cyberpunk tech |
| `fantasy` | film | magic, creatures, swords, medieval or enchanted worlds |
| `product-commercial` | film | premium product ads: macro, reveal, sonic logo |
| `documentary-nature` | documentary | real footage, wildlife, travel, journalism; literal |
| `cartoon-classic` | animation | slapstick, golden-age pastiche, mickey-mousing, gag sounds |
| `cartoon-modern` | animation | contemporary animated series/features; material-true + gag switch |
| `anime` | animation | Japanese-style action, slice-of-life, comic asides, impact frames |
| `kids` | animation | preschool, educational, children's apps: soft, musical, safe |
| `game-arcade` | games | casual/mobile/retro games and their trailers: rewards in key |
| `game-adaptive` | games | sound for a playable game: events, states, variation (engine adapters) |
| `social-shorts` | social | vertical shorts and feed ads: hook, beat cuts, phone-first |
| `comedy-meme` | social | meme edits, comedic shorts: stings, music cuts, incongruity |
| `asmr-hyperreal` | social | ASMR, food and unboxing close-ups: texture is content |
| `satisfying-mechanical` | social | oddly satisfying mechanisms, tools, restoration, gadget/gun handling: function is content |
| `sports-hype` | social | highlights, hype reels, fitness ads: beat-locked hits, crowd swells |
| `music-video` | social | a finished song is the soundtrack; SFX on its grid and in its key |

Default across all styles: a small designed set of sounds at measured
frames; no risers, whooshes or pads unless the style lists them as a
signature move; never a blip per keyframe over a constant bed.

Ties: match the picture's realism (flat 2D → stylised styles; photoreal →
film/documentary). Still tied: the taste profile's `Styles they reach for`.

Styles set the dials; **families** (`references/families/`) give the
physics of one kind of sound (mechanisms, machines, guns handled, tools,
impacts, whoosh, wind, UI, desktop gestures). A style lists the families it
leans on in its Palette.

Adding a style: copy `schemas/style.template.md`, keep the id stable
(kebab-case, never renamed), fill every section with numbers, add one row
here.
