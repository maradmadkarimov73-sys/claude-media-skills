> Read when: starting any sound job — before spotting a single frame.

# 01 · Brief — read the piece, pick a style

Goal: in under five minutes, fill `project.style`, `project.platform` and a
one-paragraph `notes` brief in the cue sheet. Everything later is judged
against that paragraph.

## 1. Read the piece (watch once, no notes, then once with notes)

Answer each line in a few words. Infer first; ask only per §4.

| Field          | What to decide                                        | Where it shows up later |
|----------------|-------------------------------------------------------|-------------------------|
| Form           | ad, explainer, trailer, short film, UI demo, game clip, social short, title sequence | style |
| Genre / tone   | 2–3 adjectives: "playful, clean, confident"            | treatment choice        |
| Realism of picture | live action · 3D · 2D flat · type-only · UI       | realism dial            |
| Audience       | kids, general, professional, gamers, luxury buyers    | density, loudness       |
| Platform       | where it plays first (feed, TV, cinema, app, game)    | loudness target, low end |
| Listening device | phone speaker, earbuds, TV, cinema, laptop          | frequency choices       |
| Sound-on odds  | autoplay muted feeds ≈ most views silent              | design must not carry meaning alone |
| Existing audio | VO? music? production sound? locked track?            | what you may not touch  |
| Emotional arc  | the feeling at 0 %, the peak, and the end             | where hero moments go   |
| Duration / fps | read from the file's metadata, never assume 30       | frame math              |

**Emotional arc in one line**, e.g. `curious → tension → release (0:21) → warm
logo`. Mark the single peak. A 15–60 s piece has one peak; a 2–5 min piece
has one per act. The peak gets the loudest, densest or most silent moment —
never all three.

## 2. Read the existing audio before designing

- **VO present** → VO is king. Every sound must leave 1–4 kHz around words;
  hero hits go in VO gaps (≥ 300 ms of no speech). Count the gaps now.
- **Music present** → find tempo (BPM) and key. Musical treatments must land on
  its grid and in its key; impacts on downbeats feel intentional, impacts
  4–6 frames off a beat feel like mistakes.
- **Music is a stock track with its own hits** → do not double them; design for
  the spaces between, or ask to cut music under the hero moment.
- **Production sound (dialogue, location)** → you are sweetening, not replacing:
  match its room and perspective.
- **Nothing** → you own the whole track; decide early whether music will come
  (it changes density by ~40 %).
- **Music you will add** → score it in *cues conformed to the cut*, not one
  wall-to-wall track: music starts and stops with story sections, **stops
  where the story holds its breath** (reveal, realisation, pre-peak), and its
  downbeats land on real picture beats (cuts, impacts, the logo). Avoid
  cliché startup-intro music (generic upbeat "inspiring" builds).

## 3. Choose a style

1. Open `references/styles/README.md`; match **form + tone + picture realism**.
2. If a taste profile exists (`./.soundexpert/profile.md`, then
   `~/.soundexpert/profile.md`), its `Styles they reach for` breaks ties and its
   `Rejects` overrides the style's palette.
3. Two styles fit? Pick the one whose **realism dial** matches the picture.
   Flat 2D type → stylised or abstract. Photoreal → literal or hyperreal.
   Mismatched realism is the commonest amateur error (a real glass smash on a
   flat vector icon).
4. Hybrid is allowed: name a base style and ≤ 2 overrides in `notes`
   ("motion-graphics, but cartoon treatment on the mascot moments").
5. Write `project.style` = the base id.

Platform → `project.platform` id from `references/mix/loudness-targets.md`.
If several, design for the **smallest speaker** first; derive each
delivery's loudness at Level.

## 4. Ask the user only when the answer changes the design

Ask at most **three** questions, in one message, each with your default:
"I'll assume X unless you say otherwise." Never ask what the file tells you.

Ask when:

| Unknown                         | Ask, because…                                  |
|---------------------------------|------------------------------------------------|
| Will music be added later?      | changes density and frequency slotting         |
| Is this VO / music locked?      | decides whether you may duck or edit it        |
| Brand sonic logo / guidelines?  | overrides palette; must be reused exactly      |
| Platform when form is ambiguous | changes loudness by up to 10 LU and low end    |
| Comedic vs earnest (when tone is genuinely ambiguous) | flips the treatment catalogue |
| Licence constraints (broadcast, client paid) | excludes CC-BY-NC, some generators |

Do not ask: fps, duration, "what style do you like?", "should the explosion
be loud?". Decide, show, let the reaction teach you (`learn/learning.md`).

Short jobs ("add a click to this button"): skip asking entirely; state the
assumption in your report.

**Two directions, one recommendation.** Instead of open questions about
taste, offer two concrete directions for the whole piece (one line each:
palette, music plan, density) and recommend one. Default to the restrained
one: a small designed set, real sources, a little energy tied to the theme
(`03-treat.md` §1b, §4). Proceed with the recommendation unless told otherwise.

## 5. Write the brief

Put this in the cue sheet `notes`, ≤ 6 lines:

```
Form: 30 s product launch, 1080p30, social feed + video platform.
Tone: confident, clean, a little playful. Picture: flat 2D + UI captures.
Audio: VO (locked), no music yet — music will be added (assume 110–125 BPM).
Arc: question (0–8 s) → product reveal 0:12 (peak) → features → logo 0:27.
Style: motion-graphics; ui-product sounds for screen captures.
Platform: social-feed (phone speaker first). Silent-view safe: yes.
```

## 6. Brief → numbers you carry forward

- **Hero budget**: 1–2 hero moments per scene / per 10–15 s, never more.
- **Density**: from the style's Dials table (cues per 10 s at weights 1/2/3).
- **Low-end budget**: phone-first → nothing important below 150 Hz without
  a 300 Hz–2 kHz harmonic layer (the phone cannot play it).
- **Loudness**: from the platform; measure later, never guess.
- **Silence plan**: where the arc wants a drop (usually 6–24 frames before the
  peak). Spotting writes it as a `silence` moment.

## Failure patterns this stage prevents

- Designing a trailer when the client made a calm explainer (tone mismatch).
- Real foley on abstract shapes (realism mismatch).
- Full-band sounds fighting a VO you were not allowed to duck.
- Ten "hero" moments in 20 s — nothing reads as hero.
- Low-end weight that disappears on the phone the piece is made for.
- A blip on every keyframe over a constant synth bed ("AI sloppy").
- Generic hype/positivity music unrelated to the piece's theme.

Sources: Thom, *Designing a Movie for Sound* (1999); Sonnenschein, *Sound
Design* (2001) ch. 1; Material Design, "Applying sound to UI". Evidence in
`research/craft.md`.
