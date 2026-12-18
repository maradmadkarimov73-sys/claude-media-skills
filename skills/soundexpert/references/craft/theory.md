> Read when: you need the *why* behind a decision — choosing a treatment, defending silence, explaining a design to the user.

# Theory — the ideas that decide real choices

Each idea ends with **→ Do**: the decision it changes.

## Chion — *Audio-Vision* (1990/1994)

**Synchresis.** A sound and an image that happen at the same instant fuse
into one event, even if the sound is "wrong" (a melon for a punch, a
projector hum for a lightsaber). The brain wants them to be one thing.
→ Do: sync beats source accuracy. A perfectly timed odd sound sells better
than a correct sound one frame late. Metaphor treatments rely on this.

**Added value.** Sound changes what we *see*: speed, weight, size, material,
mood — and we attribute the change to the image. The viewer believes the
picture was heavier, not that the sound was.
→ Do: decide what you want the picture to *appear* to be (heavier, faster,
cuter) and choose sound for that, not for literal accuracy.

**Three listening modes.**
- *Causal*: "what made that?" → literal/hyperreal sounds must be
  identifiable within ~200 ms.
- *Semantic*: "what does it mean?" → UI, alarms, codes, speech; must be
  consistent (same meaning = same sound family).
- *Reduced*: the sound's own qualities (grain, pitch, envelope) ignoring
  cause → abstract design; mograph and sci-fi live here.
→ Do: pick which mode each cue targets. A UI success sound is semantic: keep
it identical across the piece; a texture is reduced: vary it freely.

**Diegesis / on-screen, off-screen, non-diegetic.** Diegetic sound exists
in the story world; non-diegetic (score, narration, stingers) does not.
Off-screen diegetic sound (*acousmatic*: heard, source unseen) makes the
world larger than the frame; the *acousmêtre* — a voice/sound whose source
is withheld — gains power until revealed.
→ Do: horror and tension withhold the source (`offscreen`); reveal it on a
hero beat. Explainers keep sources on-screen.

**Empathetic vs anempathetic sound.** Empathetic sound matches the scene's
emotion; anempathetic sound proceeds indifferently (a music box during
violence), heightening emotion by contrast.
→ Do: the `contrapuntal` treatment; use for irony or dread, once per scene.

**Rendering vs reproduction.** Film sound *renders* the sensation (a punch's
impact on the body), it does not reproduce the recorded event.
→ Do: hyperreal is not dishonest; it is rendering. Real recordings of
punches sound weak — render instead.

**Temporal vectorisation / punctuation.** Sound gives images a direction in
time (a rising tone makes a static shot "go somewhere") and punctuates cuts.
→ Do: a still frame or slow push can carry tension with a riser or bed.

## Murch — "Dense Clarity – Clear Density" (2005), *In the Blink of an Eye*

**Encoded ↔ embodied spectrum.** Sounds sit on a line from *encoded*
(dialogue: meaning must be decoded — "violet") to *embodied* (music: felt
directly — "red"), with sound effects across the middle (footsteps near
encoded; ambiences and tonal effects near embodied).
→ Do: build a mix with elements spread across the spectrum; two encoded
things at once (VO + talky UI sounds) collide, while VO + music + one effect
coexist.

**Law of two-and-a-half.** Listeners can follow about two-and-a-half
streams of the same kind at once (e.g. footsteps of two people; a third
becomes "a crowd"). Beyond that the brain stops tracking individual sync.
→ Do: within one colour band, sync ≤ 2–3 elements precisely; group the rest
as texture. Also the limit for hero layers.

**Worldizing.** Re-recording sound by playing it in a real space
(Murch, *American Graffiti*, *THX 1138*) to give it the room's acoustics.
→ Do: `perspective` treatment; with no real room, use a convolution reverb
of a matching space and band-limit to the source device.

**Checkerboarding density.** Murch removed elements from dense mixes
(Apocalypse Now helicopter/jungle/battle) until each moment had a clear lead.
→ Do: when a mix is busy, delete rather than turn down.

## Thom — "Designing a Movie for Sound" (1999)

- Sound has power when the picture *leaves room*: off-screen action, dark or
  ambiguous images, slow motion, POV shots, long lenses, characters listening.
- The best sound is often a character's *perception*, not the objective event.
- Sound must be planned from story, not added as polish.
→ Do: look for the frames that invite sound (darkness, POV, reaction shots,
held wide shots) and give them the biggest design; leave fully-explained
action shots lighter. Ask: "what is the character hearing?" → `subjective`.

## Sonnenschein — *Sound Design: The Expressive Power of Music, Voice and Sound Effects in Cinema* (2001)

- Sound designer works with rhythm, pitch, timbre, density and *contrast*;
  emotional meaning comes from change over time.
- Sounds carry archetypal associations (low = large/threatening, high =
  small/light/near, rough = danger, smooth = calm).
- Listening states: entrained rhythms guide audience heart rate and tension.
→ Do: pitch maps size (lower = bigger: drop 3–12 st for giants); roughness
maps danger (distortion, growl layers for threat); steady pulses near
60–80 BPM calm, faster or irregular pulses agitate.

## Cross-cutting principles (all schools agree)

1. **Point of audition** follows the story's point of view, not the camera.
2. **Contrast creates size**: loud is relative to what came before 0.5–3 s
   earlier (see `silence-and-dynamics.md`).
3. **Fewer elements, clearer meaning**: hierarchy beats coverage.
4. **Consistency builds language**: a sound that means X must always mean X
   (Overwatch's "Pavlovian response" pillar; Material's semantic UI sounds).

## Where schools disagree — decision rules

| Question | School A | School B | Rule for the agent |
|----------|----------|----------|--------------------|
| Realism vs expression | Documentary/naturalist: honest recording | Hollywood rendering (Chion, Burtt): build what it *feels* like | Follow the style's realism dial; documentary-nature stays literal + sweetened ≤ 3 dB |
| Wall-to-wall vs sparse | Trailer/action: constant energy | Murch/Lievsay: subtraction, silence | Density from style; every style keeps ≥ 1 contrast drop per peak |
| Mickey-mousing | Classic animation: music traces every move | Modern film: seen as cheap/parodic | Use only in cartoon-classic, kids, playful mograph, or as intentional parody |
| Music vs effects lead | Composer-led (score carries emotion) | Sound-led (Thom: effects as score) | If music exists and is locked, effects support; if no music, effects may be the score (tonal design) |

Sources: M. Chion, *Audio-Vision* (Columbia UP, 1994); W. Murch, "Dense
Clarity – Clear Density" (Transom, 2005); R. Thom, "Designing a Movie for
Sound" (*Iris* 27, 1999); D. Sonnenschein, *Sound Design* (MWP, 2001);
Lawlor & Neumann, GDC 2016. Detail in `research/craft.md`.
