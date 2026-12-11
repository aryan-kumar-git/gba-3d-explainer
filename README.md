# GBA 3D Explainer

**A scripted pipeline for animated 3D explainer Reels: a recorded voice note goes in, and a finished 1080×1920 video with 3D scenes, captions, labels, a lip-synced presenter and a sound mix comes out.**

I built it for my Hinglish car page [@gear.badal.aryan](https://www.instagram.com/gear.badal.aryan/). Explainers ("how often should you change engine oil?", "NA vs turbo") need animation, and animation is the slow, expensive part of making a Reel. This pipeline replaces hand animation with code. Scenes are Python functions, motion is keyframed from the voice's timing, and every 2D frame is drawn by one function of time. Making a new explainer means writing a new scene module, not starting a new After Effects project.

![Twelve composited frames from the first video made with the pipeline (engine-oil change intervals): Papa vs the service booklet, a MYTH stamp on a dipstick, a dirty oil drop, odometer and calendar checks, the booklet's normal and severe pages, four driving-condition plinths, interval towers, a covered car, oil plus filter, and a simple-rule board](docs/frames.jpg)

## Design principles

1. **The voice is the clock.** The tightened voice-over produces a phrase-and-word time map. Scene cuts, camera moves, pop-ins, captions, label reveals, sound effects and the music's beat drop are all derived from it. Change a line, and everything downstream moves with it.
2. **Everything is code, nothing is downloaded.** Cars, props, text and materials are generated from primitives in Blender's Python API. Only the lighting (CC0 HDRIs), fonts, music and SFX are external assets. The visual style lives in reusable functions, so every new video starts from a library rather than a blank scene.
3. **Approve before the expensive step.** Each stage has a cheap preview made by the *same code* as the final: style frames (seconds per scene), then a storyboard PDF, then an animatic with the real voice. Only then does the overnight render start, and what was approved is what gets rendered.
4. **One frame function.** The 2D layer is `frame(t)`: give it a time and it returns the finished picture. Stills, the animatic and the final video are just different lists of `t`.
5. **Nothing is lost to a crash.** Renders are resumable PNG sequences, audio passes are deterministic, and every output can be rebuilt from the scripts.

## Pipeline

```mermaid
flowchart TD
    subgraph Audio
      A[Voice note] --> B[1 · Tighten<br/>gba_vo_tighten]
      B --> C[2 · De-echo<br/>gba_dereverb]
    end
    B -->|phrase time map| D[3 · Script timing<br/>phrases.json · captions_chunks.json]
    subgraph 3D
      E[4 · Scene library<br/>lib · props · car · engine] --> F[5 · Scene module<br/>layouts · TIMES · LABELS]
      F --> G[6 · Style frames<br/>frame.py]
    end
    D --> F
    G --> H[7 · Review<br/>stills → storyboard PDF → animatic]
    H -->|approved| I[8 · Animate + render<br/>anim_*.py · resumable Cycles<br/>· per-frame label anchors]
    I --> J[9 · Compositor<br/>frame t: cards · captions ·<br/>labels · avatar]
    D --> J
    K[Character Animator<br/>lip-sync export] --> J
    C --> L[10 · Mix<br/>music ducking · SFX on cues ·<br/>2-pass loudnorm]
    J --> M[Final MP4 + cover]
    L --> M
```

## The stages

### 1. Tighten the voice: `tools/gba_vo_tighten.py`
`gba_vo_tighten.py <in.wav> <keeps.json> <out.wav>`. `keeps.json` lists the speech ranges to keep, as `[start, end, "text", gap_after]`. The script cuts each range with a little pre- and post-roll and short fades, replaces the pauses with a fixed gap, and writes `out.map.json`, which maps old times to new ones for each phrase. That map is the clock for everything after it.

### 2. Remove room echo: `tools/gba_dereverb.py`
`gba_dereverb.py <in.wav> <out.wav> <T60_s> <floor_dB> [delay_ms]`. This is late-reverb spectral suppression (Lebart et al., 2001):
- The STFT power is smoothed recursively (about 20 ms).
- The late-reverb power is predicted as the signal's own power `delay` ms ago, decayed by the room's T60.
- The predicted reverb is subtracted with a spectral gain. The gain floor (e.g. −22 dB) stops the voice sounding underwater, and 3×3 time–frequency smoothing prevents "musical noise".

**How it's tuned:** render a few settings, score each with SRMR (an objective reverberation measure; higher means drier), and diff a Whisper transcript of every candidate against the script. A setting only passes if no word changes. I tried an AI speech-restoration model first. It sounded cleaner but rewrote numbers: "5,000 se 7,500 km tak" became nonsense syllables. For a video about numbers, that rules it out.

### 3. Script timing: `script/`
- `phrases.json`: each spoken line with its start and end time on the final timeline.
- `captions_chunks.json`: word-pop caption chunks of 1–4 Roman-Hinglish words. Each word has its own start and end time, distributed across its phrase.

Both come from the phrase map, so captions can't drift from the voice.

### 4. Scene library: `blender/lib.py`, `props.py`, `car.py`, `engine.py`, `scenes.py`
The parts every explainer is built from:

| Module | Provides |
|---|---|
| `lib.py` | Scene reset (Cycles on the Metal GPU, 1080×1920), HDRI world, principled materials (`mat`, `noisy_metal`, `flow_material` for moving energy), cyclorama studio, area lights, a tracked camera, `tube_along` (pipes along a path), and turbine-blade and volute generators. |
| `props.py` | 3D text, rounded boxes (`rbox`), bars, road and speed lines, a graph, a city block, a gauge and a pedal. |
| `car.py` | A parametric car, lofted from profile tables, with wheels, glass and lights. Paint, position and rotation are parameters. |
| `engine.py`, `turbo_rig.py` | An engine block and a cutaway turbo (from the NA-vs-turbo explainer). |
| `scenes.py` | Shared studio presets: `studio(samples, pct, hdri, …)`, `plinth`, `lights_engine`. |

A video adds its own prop module. For the oil explainer, `props_oil.py` has a service booklet with hinged pages, a dipstick with an oil film and drips, an oil drop with soot, an odometer, a flip calendar, oil vials, driving-condition plinths, interval towers, an oil can and filter, and a cloth-covered car.

### 5. The scene module (one per video): `blender/oil_scenes.py`
A scene module is the whole video described in code. It follows a small contract:

```python
TIMES = {'O01': (start_s, end_s, hero_s), ...}     # where each scene sits on the voice timeline
def O01(samples, pct): ...                          # builds the scene: props, camera, lights
O09_LABELS = {'TRAFFIC JAM': 'Cond_traffic', ...}   # 2D label text → the 3D object it points at
```

`hero_s` is the moment the style frame shows, and the pose every animation is built around. `frame.py` loads any module that follows the contract (`SCENES=my_scenes`), so the rest of the pipeline is reused unchanged.

### 6. Style frames: `blender/frame.py`, `render_previews.sh`
`render_previews.sh <outdir> [samples] [pct] [scene …]` renders one low-sample still per scene at the hero moment. It also writes each scene's label positions in screen pixels, so the 2D layer can be checked on top straight away.

### 7. Review: `compose_oil.py stills|animatic`, `make_storyboard.py`
- `compose_oil.py stills <plates>` composites each style frame with its cards, labels and caption.
- `make_storyboard.py <stills> <out.pdf>` lays out each scene's frame, timing, voice line and planned motion for sign-off.
- `compose_oil.py animatic <plates>` plays the stills over the real voice, with a slow push-in and live captions. This is the whole video's rhythm, before any animation is rendered.

### 8. Animate and render: `blender/anim_oil.py`, `render_anim_oil.sh`
`blender -b -P anim_oil.py -- <scene> <outdir> [samples] [pct] [first last]` builds a scene at its approved pose and keys its motion in time, using small helpers:

| Helper | Does |
|---|---|
| `key`, `per_frame` | Keyframes from a list of points, or from any function of time evaluated on every frame |
| `pop` | A back-eased scale-in (overshoot, then settle) at a given time |
| `show_between` | Shows an object only within a time window (constant-interpolation visibility keys) |
| `flip_sequence` | Rolls a text through values (odometer 0 → 10,000, calendar 1 → 12) by swapping text clones |
| `cam_at`, `turntable` | A slow camera orbit plus push-in centred on the hero moment, and object turntables |
| `set_origin`, `group_near` | Re-pivots objects (towers grow from their base) and groups nearby parts so they pop together |

Motion times are written as voice timestamps ("the booklet opens on *service booklet*, at 24.3 s"), not frame numbers.

On every frame, the renderer projects each `LABELS` anchor into screen space (`world_to_camera_view`) and saves `labels.json`. A 2D label such as "MIN" then stays on the dipstick's notch while the camera moves.

Renders are **resumable**: existing frames are skipped, so a crash or a sleep costs only the frame in progress. `STEP=6` renders every sixth frame as a quick motion test, and `NORENDER=1` checks the animation builds without rendering. `render_anim_oil.sh` renders every scene to local disk and moves each one to `frames/anim/` when it's complete. This matters when `frames/` is a cloud-synced folder, because those time out on thousands of small writes.

### 9. Compositor: `compose_oil.py`
`frame(t)` builds a frame in this order:
1. **The 3D plate** for that moment: the rendered frame, or a still with a slow push-in for scenes that don't need 3D motion.
2. **Labels** that follow their 3D objects (from `labels.json`) and pop in on their word.
3. **Scene graphics**: title cards, a MYTH stamp, a ✓/✗ checklist, a rule board, an end card.
4. **The presenter avatar**: a Character Animator lip-sync PNG export. Its offset is fixed automatically: the export came out 96 px higher than the artwork, so the compositor finds the drawing's bounding box and re-seats it, then adds blinks on a schedule.
5. **Word-pop captions**: the active word turns orange, the line shrinks to fit, and it sits on true centre (x = 540) inside Instagram's safe zone.

The scene's content is configured in plain data at the top of the file: `CARDS` (text cards at timestamps), `LABEL_TIMES`, `RULES` and `PLATE` (scenes that reuse another scene's render).

### 10. Mix: `mix_oil.py`
- **Voice:** the cleaned voice-over.
- **Music:** a CC0 track, offset so its beat drop lands as the hook ends, sidechain-ducked under the voice, and dipped for the dramatic pause.
- **SFX:** `EVENTS` lists each effect as `(time, sound, gain)`. There is a whoosh on every cut and pops, dings, buzzes and impacts on picture events.
- **Loudness:** two-pass `loudnorm` to −14 LUFS integrated and −1.5 dBTP (the Instagram/YouTube target), then muxed with the picture.

`finish_oil.sh` runs the compositor, the mix and the mux, then prints the loudness and format checks.

### Packaging: `make_cover_oil.py`
Makes a 1080×1920 cover with the headline kept inside Instagram's 3:4 profile-grid crop, and a preview of that crop.

## Making a new explainer

1. Record the voice. Write `keeps.json`, then run **tighten** and **de-echo**. Build `phrases.json` and `captions_chunks.json` from the phrase map.
2. Copy `blender/oil_scenes.py` to `blender/<topic>_scenes.py`. Set `TIMES` from the phrase map, write one function per scene using the library, add `*_LABELS`, and put any new props in `props_<topic>.py`.
3. Run `SCENES=<topic>_scenes ./render_previews.sh /tmp/previews` and iterate on the layouts.
4. Copy `compose_oil.py` and set its `CARDS`, `LABEL_TIMES` and scene graphics. Make the stills, the storyboard and the animatic, and get sign-off.
5. Copy `anim_oil.py` and key each scene's motion on its words. Test with `STEP=6`, then run the full render.
6. Set the mix `EVENTS`, run `finish_oil.sh`, and make the cover.

## First video: "Engine oil: 5,000 or 10,000 km?"

| | |
|---|---|
| Output | 74.8 s, 1080×1920, 30 fps, −14 LUFS |
| Scenes | 17. Thirteen are animated in Blender; four reuse a plate or a still. |
| Rendered | 1,715 frames in Cycles (Metal GPU, 32 samples, OpenImageDenoise), about 20 s per frame on an Apple Silicon laptop |
| Captions | 82 word-pop chunks in Roman Hinglish |
| 3D models downloaded | 0 |
| Voice clean-up | SRMR 4.61 → 5.58 (about 21% drier), with every word kept |

## Setup

Requirements: macOS on Apple Silicon (the render uses the Metal GPU; on other platforms, change the Cycles device in `lib.reset`), Blender 5.x, Python 3.10+, `ffmpeg`, and Chrome for the storyboard PDF.

```bash
pip install -r requirements.txt
# free assets (sources in assets/*CREDITS.txt): fonts → assets/fonts, HDRIs → assets/hdri,
# music → assets/music, SFX → assets/sfx
python3 tools/gba_vo_tighten.py raw_voice.wav keeps.json audio/vo_tight.wav
python3 tools/gba_dereverb.py audio/vo_tight.wav audio/vo_v3_75s_clean.wav 0.9 -22 40
./render_previews.sh /tmp/previews 12 35
python3 compose_oil.py stills /tmp/previews
python3 make_storyboard.py frames/composite storyboard.pdf
python3 compose_oil.py animatic /tmp/previews
./render_anim_oil.sh 32 && ./finish_oil.sh            # → render/OilChange_final.mp4
```

Environment variables: `BLENDER` (Blender binary), `SCENES` (scene module), `GBA_FONTS`, `GBA_HDRI`, `GBA_MUSIC`, `GBA_SFX` (asset folders), `GBA_TMP` (scratch frames), `STEP`, `NORENDER`.

The voice recording and the presenter's Character Animator puppet are not included. The avatar's preview poses come from `avatar/make_avatar.py` (`--preview`, `--show <viseme>`, saved as `avatar/prev_*.png`), and the lip-sync PNG export goes in `avatar/export/`.

## Known limits and next steps

- Scene timings are mirrored in the scene module and the compositor. They should come from one generated file.
- The per-video scripts (`anim_oil`, `compose_oil`, `mix_oil`) are copied and edited for each new video. The next step is to split them into a shared engine plus a per-video config, in the same way the scene module already works.
- Rendering takes overnight on a laptop. Eevee previews or a render farm would shorten the loop.

## Repo layout

```
tools/                 gba_vo_tighten.py (voice tightening + time map), gba_dereverb.py (de-echo)
script/                phrase timings and caption chunks (from the time map)
blender/lib.py         materials, studio, HDRI world, lights, camera, curves
blender/props.py       generic props;  car.py  parametric car;  engine.py + turbo_rig.py
blender/scenes.py      shared studio presets
blender/props_oil.py   the oil video's props
blender/oil_scenes.py  the oil video's scene module (TIMES, scenes, LABELS)
blender/frame.py       style-frame renderer (any scene module)
blender/anim_oil.py    animation + resumable render + label anchors
compose_oil.py         2D layer: frame(t) → stills / animatic / final
mix_oil.py             voice + music + SFX → −14 LUFS master
make_storyboard.py     storyboard PDF;  make_cover_oil.py  cover
avatar/                presenter cartoon (Character Animator layer names) and the "Papa" cartoon, drawn as SVG in code
```

## Credits and license

The HDRIs are from [Poly Haven](https://polyhaven.com) and the music and SFX are from Freesound via Openverse. All are CC0, and the details are in `assets/`. The fonts are Anton, Barlow Condensed and Montserrat (Google Fonts, OFL).

Code: MIT.
