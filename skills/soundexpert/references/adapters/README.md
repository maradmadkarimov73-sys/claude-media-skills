> Read when: the tool you are driving has no adapter file here, or you are unsure which path to take.

# Any tool: the universal path

Every tool on the market can play a WAV on a timeline. So every adapter reduces
to one of three paths. Pick the first one the tool supports.

| Path | Use when | Steps |
|---|---|---|
| **1. One mix** | The tool only needs finished sound (most HTML/code video tools, online editors, social apps, game cutscenes). | `se.py mix cues.json -o mix.wav` → import `mix.wav` at 0 s on one track. Or `--mux picture.mp4` to finish without the tool. |
| **2. Stems** | The user will rebalance later (a client edit, a DAW). | `se.py mix cues.json -o mix.wav --stems stems/` → one WAV per bus (`dx`, `music`, `sfx`, `amb`), all starting at 0 s. Import each at 0 s on its own track. |
| **3. Cue by cue** | The tool must own each sound (an NLE the user keeps editing, a game engine, a tool with a cue-sheet verb). | Place each cue at its derived time (`ARCHITECTURE.md`). Use the tool's adapter, [otio.md](otio.md) for NLEs, or the tool's scripting API. |

Rules for all three:

- Time is always derived: `moment.t + offset_ms/1000 − sync_point_s`. Never
  hand-place by ear.
- Paths 1 and 2 bake gain, fades, pitch, ducking and loudness into the file,
  so the tool only has to place audio. That is why they work everywhere.
- After the tool renders, check that its export carries your mix:
  `se.py loudness exported.mp4 --reference mix.wav`. Tools resample, normalise
  or drop audio without telling you.
- Match the picture's frame rate and the tool's sample rate (48 kHz unless the
  tool says otherwise).

## Code and HTML video tools

These render a page or a component to video. Sound is one tag or one component
with a start time, so use path 1, or path 3 if the tool can set the start time
and volume per clip.

| Tool | Adapter |
|---|---|
| HyperFrames | [hyperframes.md](hyperframes.md) |
| Remotion | [remotion.md](remotion.md) |
| OpenMontage (agent video pipeline) | [openmontage.md](openmontage.md) |
| Motion Canvas, Revideo, Manim, Lottie players, anything else | Path 1: mux `mix.wav` onto the rendered video with `se.py mix --mux`. |
