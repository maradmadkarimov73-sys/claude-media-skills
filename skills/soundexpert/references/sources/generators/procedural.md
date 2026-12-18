> Read when: a cue is a simple synthetic shape (UI click/confirm/pop, glitch, sparkle, whoosh, riser, sub-boom, suck-back, room-tone bed) and you have ffmpeg — no account, no licence risk, exact length.

# Procedural synthesis with ffmpeg (`tool: "procedural"`)

> Physically-modelled recipes (latches, ratchets, slide racks, magazines,
> casings, motors, presses, conveyors, hiss, hum, whoosh with Doppler, wind,
> mouse clicks, keys, toggles, drag, resize, snap, scroll) live in
> `scripts/se.py synth` — `se.py synth --list`; physics in
> `references/families/README.md`. Use the ffmpeg one-liners below for
> simple tonal shapes.

- **Good at:** UI sounds, beeps, retro/8-bit, risers, sub drops, noise whooshes, glitches,
  placeholder beds, seamless loops, exact durations and perfectly known sync points.
- **Bad at:** anything the audience knows from life (doors, glass, voices, footsteps).
  Use as a layer (transient or sub sweetener) under recorded material, not as the hero
  of a realistic scene.
- **Max length:** unlimited. **Loop:** yes (crossfade recipe below). **Cost:** free.
- **Licence:** your own output → `terms: "generated"`, `source: "procedural"`, no credit.
- **Sync point:** you know it from the formula (click = 0, whoosh = envelope peak, riser =
  end, boom = 0). Write it straight into `sync_point_s`.
- Store the full command in `cue.query.generate.prompt` so the cue is regenerable.

All recipes below were rendered and measured with ffmpeg 8 (48 kHz). `aevalsrc` evaluates
a formula per sample; `t` is time in seconds; `random(0)*2-1` is white noise.
Short sounds (< 0.4 s) have no integrated LUFS — level them by peak (Level stage).

## UI

```bash
# Click / tap (60 ms): noise tick + 2.5 kHz ping, fast decay. sync 0.000
ffmpeg -f lavfi -i "aevalsrc='(0.6*sin(2*PI*2500*t)+0.4*(random(0)*2-1)*lt(t,0.003))*exp(-t*180)':s=48000:d=0.06" -ac 2 ui_click.wav
# Confirm (two-tone up, 140 ms): 880 → 1320 Hz. sync 0.000
ffmpeg -f lavfi -i "aevalsrc='0.5*sin(2*PI*(880+440*gte(t,0.07))*t)*exp(-mod(t,0.07)*30)':s=48000:d=0.14" -af "afade=t=out:st=0.12:d=0.02" -ac 2 ui_confirm.wav
# Error: swap to 440 → 330 Hz, square-ish: replace sin(...) with sgn(sin(...))*0.3
# Pop / boop (150 ms, downward chirp — bubbles, appear, toggle). sync 0.000
ffmpeg -f lavfi -i "aevalsrc='0.7*sin(2*PI*(900*t-2500*t*t))*exp(-t*25)':s=48000:d=0.15" -ac 2 pop.wav
# Glitch (400 ms stutter, bitcrushed). sync 0.000
ffmpeg -f lavfi -i "aevalsrc='0.5*sgn(sin(2*PI*(300+900*mod(floor(t*40),3))*t))*lt(mod(t,0.05),0.03)':s=48000:d=0.4" -af "acrusher=bits=6:samples=8:mix=1" -ac 2 glitch.wav
# Sparkle / shimmer (1.5 s, wobbling high pings + echo). sync 0.000
ffmpeg -f lavfi -i "aevalsrc='0.3*sin(2*PI*(3000+2000*sin(t*37))*t)*exp(-mod(t,0.08)*40)*exp(-t*1.5)':s=48000:d=1.5" -af "aecho=0.8:0.6:60|120:0.4|0.25" -ac 2 sparkle.wav
```

Variation: change the frequencies ±5–10 % per repeat (`2500` → `2350`/`2650`), or render
once and let Build apply `pitch_semitones` ±1–2.

## Motion

```bash
# Whoosh (700 ms): pink noise, Gaussian swell peaking at 0.35 s, band-limited. sync 0.350
ffmpeg -f lavfi -i "anoisesrc=c=pink:d=0.7:r=48000:a=0.8" -af "volume='exp(-pow((t-0.35)/0.12,2))':eval=frame,highpass=f=300,lowpass=f=6000" -ac 2 whoosh.wav
#   faster = smaller 0.12 · darker/bigger = lowpass 2500 · airy/small = highpass 1500
#   moving L→R: drop -ac 2 and append ,aeval='val(0)*(1-t/0.7)|val(0)*(t/0.7)':c=stereo to -af
# Suck-back / reverse swell (1.2 s) into a cut or impact. sync 1.200 (the end)
ffmpeg -f lavfi -i "anoisesrc=c=white:d=1.2:r=48000:a=0.6" -af "volume='exp(-t*4)':eval=frame,lowpass=f=5000,areverse" -ac 2 suckback.wav
```

## Build and hit

```bash
# Riser (3 s): exponential sine sweep 200 → 2000 Hz + noise, quadratic gain. sync 3.000
ffmpeg -f lavfi -i "aevalsrc='(0.4*sin(2*PI*200*3/log(10)*(pow(10,t/3)-1))+0.15*(random(0)*2-1))*pow(t/3,2)':s=48000:d=3" -af "highpass=f=150" -ac 2 riser.wav
#   length L s: replace every 3 by L. Higher top: 200*… sweeps ×10; use pow(20,t/L) and log(20) for ×20.
# Sub boom / impact low layer (1.5 s): 60→30 Hz pitch drop + click. sync 0.000
ffmpeg -f lavfi -i "aevalsrc='0.9*sin(2*PI*(30*t+7.5*(1-exp(-4*t))))*exp(-t*3)+0.5*(random(0)*2-1)*exp(-t*200)':s=48000:d=1.5" -af "lowpass=f=4000" -ac 2 impact_boom.wav
```

Layer the boom under a found impact as `layer: "body"` or `sweetener`; it adds weight
without changing the recognisable transient.

## Beds and loops

```bash
# Room tone (10 s): brown noise, low-passed, -12 dB.
ffmpeg -f lavfi -i "anoisesrc=c=brown:d=10:r=48000:a=0.3" -af "lowpass=f=400,volume=-12dB" -ac 2 roomtone.wav
# Make ANY bed loop seamlessly: N-second loop from an (N+X)-second source, X-second crossfade
# (here N=10, X=2): tail [10,12] crossfades into head [0,2], then body [2,10].
ffmpeg -i src.wav -filter_complex "[0]atrim=0:10,asetpts=PTS-STARTPTS[a];[0]atrim=10:12,asetpts=PTS-STARTPTS[t];[a]atrim=0:2,asetpts=PTS-STARTPTS[h];[a]atrim=2:10,asetpts=PTS-STARTPTS[body];[t][h]acrossfade=d=2:c1=tri:c2=tri[x];[x][body]concat=n=2:v=0:a=1" loop.wav
```

The loop recipe works on found or generated ambiences too — use it whenever a bed must
run longer than its file (`cue.duration_s` > file length).

## Retro / 8-bit

Square = `sgn(sin(2*PI*f*t))`; triangle = `asin(sin(2*PI*f*t))*2/PI`.
Coin: `f = 988` for 0.08 s then `1319` to 0.35 s → `0.3*sgn(sin(2*PI*(988+331*gte(t,0.08))*t))*exp(-t*6)`.
Jump: rising chirp `sin(2*PI*(300*t+900*t*t))` 0.25 s. Laser: falling `sin(2*PI*(2000*t-3000*t*t))` 0.3 s.
Browser alternative: jsfxr (sfxr.me) — presets pickup/laser/explosion/powerup/hit/jump/blip; outputs WAV, free to use.

## After rendering

Trim nothing (lengths are exact), check peak ≤ −1 dBFS
(`ffmpeg -i f.wav -af astats -f null -` → "Peak level dB"), embed metadata
(`organising.md`), file as `<cueId>_UIClick_Soft Tick_SE_proc.wav`.
