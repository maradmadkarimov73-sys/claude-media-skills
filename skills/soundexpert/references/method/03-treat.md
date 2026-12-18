> Read when: deciding what each moment should sound like — after Spot, before Source.

# 03 · Treat — the treatment catalogue and how to choose

A treatment is a *decision about meaning*, not a file. Each cue gets
`treatment` (an id below) and `intent` (one sentence: what the viewer must
feel or notice). Source and Build execute that sentence.

## 1. Catalogue (stable ids — extend, never rename)

| id | What it does | Use when | Avoid when |
|----|--------------|----------|------------|
| `literal` | The sound the object would really make, at the right distance. | Live action, documentary, realism dial = literal. | Abstract or flat graphics (sounds wrong-sized). |
| `hyperreal` | Real source, exaggerated: closer, bigger, longer, with sub and detail no mic hears. | Action, trailers, ads, product macro shots, ASMR. | Quiet drama, documentary ethics. |
| `sweetened` | Production/literal sound + 1–2 added layers (sub, crack, shimmer) the viewer doesn't consciously notice. | Real picture that needs more weight without changing its nature. | Already loud scenes (adds mud, not weight). |
| `cartoon` | Incongruous, named comedic sounds: boing, slide whistle, bonk, zip, pop, squeak. Meaning over physics. | Comedy, kids, mascots, memes. | Earnest tone; any picture asking to be believed. |
| `mickey-mouse` | Pitched/musical gesture that traces motion exactly: rising pitch up, falling down, a note per step. | Cartoon-classic, playful mograph, kids. Short (< 2 s) gestures. | With score already doing it; drama (reads as parody). |
| `musical` | Tonal sound pitched to the score's key (chimes, plucks, tuned hits) on or near the grid. | Mograph, UI, logos, any piece with music. | No music and a literal style. |
| `rhythmic` | Sounds placed on the tempo grid (beat or subdivision), even if picture is ±2 f off. | Music-led edits, montages, social shorts. | Impacts that must read as physical contact. |
| `abstract` | Synthetic, non-referential tones/textures (sine blips, granular, noise sweeps). | Flat graphics, data viz, sci-fi UI, tech brands. | Photoreal objects. |
| `metaphor` | Sound from a *different* source that carries the feeling: animal in an engine, heartbeat in a bass drum, ice cracking for tension. | Hero moments needing character (creature, villain, product personality). | Where the substitute is recognisable and comic by accident. |
| `anticipation` | Build *into* the moment: riser, reverse swell, inhale, suck-back, pre-whoosh, ending exactly on `t`. | Reveals, hero impacts, transitions, logo lands. | More than ~2 per 30 s (fatigue). |
| `prelap` | Next scene's sound starts 0.3–2 s before the cut (J-cut); or this scene's tail carries over (L-cut). | `place` changes, smoothing hard cuts, leading the audience. | Comedy hard cuts (the hard cut is the joke). |
| `perspective` | The sound as heard from a specific position: distance, behind glass, under water, through a wall, in a phone. | Camera POV changes, establishing space. | When clarity matters more than space (UI). |
| `subjective` | What a character perceives inside: tinnitus, muffled world, heartbeat, time-stretch, focus on one sound. | Shock, trauma, concentration, dream, flashback. | More than one subjective passage per scene. |
| `offscreen` | Sound of something not shown; the audience imagines it (Chion: acousmatic). | Horror, tension, budget limits, scale beyond frame. | Explainers (confuses). |
| `contrapuntal` | Sound that *contradicts* picture: calm music over violence, a tiny squeak for a huge robot. | Irony, comedy, dread. | When the audience might think it is a mistake (needs clear intent). |
| `minimal` | One understated element, low level, short; the picture does the work. | Luxury, drama, documentary, weight-2/3 moments in calm pieces. | Hero moments of loud styles. |
| `silence` | Remove sound: full drop-out, or everything but one element (room tone, a breath). | Before heroes, at shocks, at emotional peaks. | Silent-view-heavy platforms where it reads as a bug (keep ≥ room tone). |

Combinations are normal: `hyperreal` + `anticipation` (trailer hit),
`musical` + `rhythmic` (mograph), `silence` → `hyperreal` (pre-hit drop).
Store the dominant one in `treatment`; mention the other in `intent`.

## 1b. Restraint defaults (lessons from real client films)

- **No risers, whooshes or pads by default.** Use them only where the style
  file lists them as a signature move (trailer, sports-hype, anime action…)
  or a specific hero moment earns one. Mograph, UI and explainers start
  without them.
- **No fake hype, fake positivity or cliché startup-intro music** (generic
  ukulele/clap-and-whistle optimism, stock "inspiring corporate" builds).
- **Aim**: a little energy, tied to the piece's theme, easy to listen to.
  Prefer real, specific sources (the product's actual clicks, keys,
  materials) over generic designed sounds.
- **Anti-pattern**: a blip on every keyframe or label over a constant synth
  bed — called "AI sloppy" by a real client. Density follows story weight
  (02-spot §6).

## 2. Default treatment by style

Each style file has a **Moment → treatment** table. Use it for weight 2–3
moments without brainstorming. Brainstorm only weight-1 moments and any
moment the default visibly fails.

## 2b. Families: the physics behind a treatment

When the moment is a mechanism, machine, tool, gun handled, impact,
whoosh, wind, UI control or desktop gesture, open its family file in
`references/families/` before choosing: it gives the sentence of contacts,
the frequencies and times to design to, and the hero to sync. Write the
family id into `cue.family`.

## 3. Brainstorm method for hero moments (≥ 3 options)

For each weight-1 moment, write three options, each from a *different*
column of thinking:

1. **Literal axis** — what would it really sound like? (`literal`, `hyperreal`,
   `sweetened`, `perspective`)
2. **Emotional axis** — what should the viewer *feel*? (`metaphor`,
   `subjective`, `musical`, `anticipation`)
3. **Contrast axis** — what would surprise? (`silence`, `contrapuntal`,
   `minimal`, `cartoon`, `offscreen`)

Write each as: `treatment — sounds — intent`. Example, product phone lands
on table (hero, motion-graphics style, music at 120 BPM in A minor):

- A. `hyperreal` — deep wood thud + glass tick + sub drop 50 Hz — "it's solid, premium".
- B. `musical` — tuned low hit on A + bell shimmer in key — "it's elegant, part of the music".
- C. `silence` — music cuts 8 frames before; only a soft tick on contact; music returns on the logo — "lean in, this is the moment".

## 4. Pick one — decision rules, in order

1. **Brief fit**: reject options that contradict the tone line or realism dial.
2. **Contrast with neighbours**: the hero must differ from the 3 s around it
   in at least one of level, density, spectrum, or tonality. If the scene is
   dense → prefer silence/minimal; sparse → prefer hyperreal/musical.
3. **Arc position**: the piece's single peak may use the biggest option; a
   hero before the peak takes the *second* biggest so the peak still grows.
4. **Silent-view test**: the picture must still work muted; sound adds, never
   carries the only copy of information (except UI feedback in product demos).
5. **Taste profile**: `Keeps` raise an option, `Rejects` remove it.
6. **Cost**: if two options tie, take the one buildable with fewer layers.

Write the winner's intent in the cue. Keep the runners-up in `note` — they are
the first thing to offer when the user says "try something else".

**Show the user two directions, recommend one.** For the piece as a whole
(not per moment), describe two coherent directions in one line each — e.g.
"A: dry real clicks and keys, music only under the reveal (recommended);
B: tuned musical pops on the grid, music throughout" — say which you
recommend and why in one clause, then build the recommended one unless the
user picks the other. Never present more than two; never present none.

## 5. Decide what stays silent

- A weight-3 moment within 0.5 s before a hero: silent.
- Moves the camera makes (pans, push-ins) in calm pieces: silent or one bed.
- Text that VO is reading aloud: silent (VO already marks it).
- Fades in/out: silent (no transient on screen = no transient in sound).
- Anything where the music already has an accent on that frame: silent or
  merge (pitch your sound to the accent).

## 6. Intent sentence rules

- One sentence, a *viewer* feeling or perception: "feel the weight land",
  "notice the new feature", "laugh at the deflation".
- Never a sound description ("a whoosh"); that belongs in `query`.
- Review (`07-review.md`) checks each hero against its intent.

## 7. Quick map: moment kind → first-choice treatment (when no style says)

| Kind | Realistic picture | Stylised picture |
|------|-------------------|------------------|
| impact | `hyperreal` / `sweetened` | `musical` / `cartoon` |
| appear | `minimal` (foley) | `musical` (pop/pluck) |
| move | `literal` pass-by | `abstract` whoosh |
| transform | `sweetened` mech | `anticipation` + `musical` |
| text | silent | `musical` / `abstract` tick |
| ui | `literal` click | `musical` |
| beat | `silence` → hit | `anticipation` → `musical` |
| place | `prelap` ambience | `prelap` bed change |
| cut | hit only if tonal shift | `rhythmic` |

Sources: Chion, *Audio-Vision* (1994); Thom, *Designing a Movie for Sound*;
Sonnenschein, *Sound Design* (2001); Treg Brown (incongruity); Bryan Jerden
on trailer silence (Designing Sound, 2012). See `research/craft.md`.
