> Read when: you need a proven technique for a hard moment — a creature, a weapon, a comedic beat, a UI system, a game mix — and want the method behind a famous result.

# Masters — attributable methods you can reuse

Techniques, not trivia. Each entry: what they did → the reusable recipe.

## Film

**Ben Burtt** (Star Wars, Raiders, WALL·E)
- *Used-universe found sound*: lightsaber = idling projector motor hum +
  TV picture-tube buzz; swings made by playing the hum through a speaker and
  sweeping a microphone past it (real Doppler and phasing).
  → Recipe: for any "energy" object, combine a steady mechanical hum (body)
  with an electrical buzz (sweetener); make motion by moving the source or
  automating pitch ±1–3 st + a band sweep timed to the swing.
- *Organic for the mechanical*: blasters from striking a steel antenna guy
  wire; robot voices from processed human/animal sounds.
  → Recipe: sci-fi sounds feel real when their source is real (`metaphor`);
  avoid pure synth for hero props.

**Gary Rydstrom** (Jurassic Park, Toy Story, Saving Private Ryan)
- T-rex roar: baby elephant scream (high, identity) over tiger/alligator
  lows (body), slowed. Creatures = *several* animals, each owning a band.
  → Recipe: creature = high identity layer + low body layer + breath/texture;
  pitch the low layer down 5–12 st; no single recognisable animal.
- Saving Private Ryan: subjective shell-shock passage — world muffled,
  high-frequency ring, then sound returns.
  → Recipe: `subjective` = low-pass 300–800 Hz on everything + tinnitus
  sine 3–8 kHz at low level + heartbeat/breath; return over 0.5–2 s.
- Pixar: sound comes from the character's *material* (plastic toy feet,
  not human footsteps).
  → Recipe: foley follows what the object is made of, not what it imitates.

**Walter Murch** (Apocalypse Now, THX 1138, The Conversation)
- Worldizing; law of two-and-a-half; encoded/embodied spectrum; removing
  layers instead of turning them down (see `theory.md`).
  → Recipe: when a moment is busy, keep ≤ 2–3 tracked elements per band.

**Randy Thom** (Forrest Gump, Cast Away, How to Train Your Dragon)
- Designs from story and point of view; argues picture must leave room for
  sound (darkness, off-screen, POV, slow motion).
  → Recipe: find the shot that withholds information visually and give it
  the strongest sound; Cast Away-style sparseness (ocean/wind only) where the
  character is alone.

**Skip Lievsay** (Coen brothers, Gravity)
- No Country for Old Men: near-absent score; tension carried by ambience,
  wind, footsteps, silence; tiny sounds (a beeping transceiver, a cap
  release) become heroes.
  → Recipe for tension: remove music, lower the ambience bed, make one small
  sound the focus; quiet makes every small sound loud.

**Ren Klyce** (David Fincher's films)
- Restraint: ambience and tone designed so the audience never notices sound
  design; precise, controlled rooms.
  → Recipe for drama: room tone consistent per space, effects 3–6 dB
  quieter than instinct, no sweeteners the viewer can name.

**Trailer practice** (Bryan Jerden and trailer houses)
- Riser → cut to near-silence → hit; braaam punctuation on title cards;
  sub drops under hits. Silence must be planned at picture edit.
  → Recipe: `anticipation` 1–4 s riser, cut 6–15 f before hit, hit =
  transient + body + sub drop + tail ≥ 2 s; one per act.

## Animation

**Treg Brown** (Warner Bros. cartoons, 1930s–60s)
- Incongruity: the *wrong* sound is funnier (a tiny squeak for a big fall);
  synced via exposure/bar sheets frame by frame.
  → Recipe for `cartoon`: pick sounds for the joke, not physics; sync on the
  exact frame; very short reaction gaps (2–6 f) before the punch sound.

**Classic Disney / Jimmy MacDonald, Carl Stalling** (mickey-mousing)
- Props performed to picture; music traces action note-for-note (Stalling at
  Warner: quoting popular tunes to comment on action).
  → Recipe for `mickey-mouse`: ascending scale for climbing, glissando for
  falls, a pizzicato per tiptoe; keep in the score's key.

**Hanna-Barbera library** — reusable signature effects (zips, boings,
ricochets) became a vocabulary audiences read instantly.
  → Recipe: comedic vocabulary = consistent set; repeat the same signature
  sound for the same gag type (unlike realistic repeats, which must vary).

## Games

**Overwatch — Scott Lawlor & Tomas Neumann (GDC 2016)**
- Pillars: hero VO, clear mix, pinpoint accuracy, gameplay information,
  Pavlovian response. "Play by sound": each hero's footsteps identifiable;
  enemy footsteps louder than allies; an *importance system* raises sounds
  from the threats most relevant to the player (aiming at you, near you).
  Mercy's heal beam rises in pitch as health rises.
  → Recipe: in interactive or info-driven pieces, sound encodes state: map
  a value to pitch (rising = good/filling); rank sounds by relevance and duck
  the rest; one sound = one meaning, always.

**Martin Stig Andersen** (Limbo, Inside)
- Electroacoustic, Schaeffer-inspired: reduced listening, blurred line
  between ambience, effects and music.
  → Recipe for minimal/atmospheric styles: let ambience be the score; process
  real recordings into tonal textures rather than adding music.

**Nintendo practice (Koji Kondo era onward)**
- Interaction sounds tuned to the music's key and rhythm; feedback sounds
  short, bright, distinct per meaning (coin, jump, power-up).
  → Recipe: game-arcade and UI — pitch rewards to the key, rising intervals
  (major 3rd/5th/octave) for gains, falling/minor for losses.

**Game mixing (Rob Bridgett, *Game Audio Mixing*)**
- Mixing by states/snapshots: the mix changes per game state (explore,
  combat, menu); priority and voice limits instead of everything playing.
  → Recipe for adaptive: define 3–5 states; per state, which buses duck and
  by how much; cap concurrent voices per sound (e.g. 3–6).

## Interface and motion graphics

**Material Design sound (Google)**
- Sound categories: hero sounds (rare celebration moments), primary UX
  sounds (key actions), secondary (minor), ringtones/alerts; silence is the
  default. Sounds should share one family and match brand.
  → Recipe for ui-product: ≤ 5–8 sounds in a product family; hero sound only
  for completion moments; most interactions silent.

**Shopify Polaris sound guidance**
- Short sounds ≤ 250 ms, long ≤ 1 s.
  → Recipe: UI clicks 20–120 ms, confirmations 150–400 ms, celebratory ≤ 1 s.

**Sonic branding / mograph studios (practice)**
- Sound logo 1–3 s, 3–5 notes, tied to a brand palette; whooshes, clicks and
  tonal plucks pitched to the track's key; every on-screen element motion has
  a "material".
  → Recipe: give the brand 1 timbre family (e.g. glassy plucks + soft
  airy whooshes) and stick to it; the logo sting is the only hero.

Sources: listed per name in `research/craft.md` (interviews, GDC Vault,
Material Design, Polaris, Designing Sound, NPR, A Sound Effect).
