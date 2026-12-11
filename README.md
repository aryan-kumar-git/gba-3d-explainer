# GBA 3D Explainer

**A scripted pipeline that turns a recorded voice note into a 75-second animated 3D explainer Reel.**
I built it for my Hinglish car page [@gear.badal.aryan](https://www.instagram.com/gear.badal.aryan/). The first video it made answers a question every Indian car owner argues about: *how often should you actually change engine oil? Papa says 5,000 km, the service booklet says 10,000.*

There is no hand animation and no downloaded 3D model. Every object (the cars, the service booklet, the dipstick, the oil drop, the odometer, the calendar) is built from primitives in Python. Every move is keyframed from the voice-over's timing. One Python function draws every 2D frame.

![Twelve composited frames from the Oil Change explainer: Papa vs the service booklet, a MYTH stamp on the dipstick, a dirty oil drop, odometer and calendar ticks, the booklet's normal and severe pages, four driving-condition plinths, interval towers, a covered car with a calendar, oil plus filter, and a simple-rule board](docs/frames.jpg)

## At a glance

| | |
|---|---|
| Length | 74.8 s, 1080×1920, 30 fps |
| Scenes | 17. Thirteen are animated in Blender; four reuse a plate or a still. |
| Rendered frames | 1,715 in Blender Cycles (Metal GPU, 32 samples + OpenImageDenoise) |
| Captions | 82 word-pop chunks in Roman Hinglish, timed to the voice |
| 3D models downloaded | **0**. Every prop is generated in code. |
| Voice clean-up | Room echo reduced by about 21% (SRMR 4.61 → 5.58), with every word kept |
| Loudness | −14 LUFS integrated, −1.5 dBTP, Instagram/YouTube target |

## How it works

```mermaid
flowchart LR
    A[Voice note] --> B[gba_vo_tighten<br/>cut pauses,<br/>phrase time map]
    B --> C[gba_dereverb<br/>late-reverb<br/>suppression]
    C --> D[Script timing<br/>phrases + word-pop<br/>caption chunks]
    D --> E[Blender scene library<br/>style frames]
    E --> F[Storyboard PDF<br/>+ animatic]
    F --> G[anim_oil<br/>keyframes, resumable<br/>Cycles render,<br/>3D→2D label anchors]
    G --> H[compose_oil<br/>cards, captions, labels,<br/>lip-synced avatar]
    D --> H
    H --> I[mix_oil<br/>music ducking, SFX on<br/>picture cues, −14 LUFS]
    I --> J[Final MP4<br/>+ cover]
```

| Step | Script | What it does |
|---|---|---|
| Tighten | `tools/gba_vo_tighten.py` | Keeps the spoken phrases, replaces the pauses with short fixed gaps, and writes a time map from old to new times for each phrase. Everything downstream is timed from that map. |
| De-echo | `tools/gba_dereverb.py` | Lebart-style late-reverb spectral suppression: it estimates the reverb tail from the signal's own past and subtracts it, with a gain floor so the voice never sounds underwater. |
| Scene library | `blender/lib.py`, `props.py`, `props_oil.py`, `car.py`, `engine.py` | Procedural materials, a studio cyclorama, HDRI lighting, rounded boxes, 3D text, tubes along curves. Props include parametric cars, a service booklet with hinged pages, a dipstick with an oil film and drips, an oil drop with soot particles, an odometer, a flip calendar, interval towers and a cloth-covered car. |
| Layouts | `blender/oil_scenes.py` | One function per scene: props, camera and lights, plus the scene's start and end times and its 3D label anchors. |
| Style frames | `blender/frame.py`, `render_previews.sh` | A single still per scene for layout review. |
| Storyboard | `make_storyboard.py` | A PDF of every scene's still, its voice line and its timing, for sign-off before the long render. |
| Animate + render | `blender/anim_oil.py`, `render_anim_oil.sh` | Keyframes each scene from the script timings: camera orbits and pushes, back-eased pop-ins, the booklet opening, the odometer rolling 0 → 10,000, the calendar flipping 1 → 12, the oil turning from amber to black, towers growing. It renders a resumable PNG sequence, and for every frame it projects each 3D label anchor to screen space (`labels.json`). |
| 2D layer | `compose_oil.py` | `frame(t)` draws one moment: title cards, the Papa card, a MYTH stamp, word-pop captions, labels that track their 3D objects, the lip-synced avatar and the end card. The same function makes the stills, the animatic and the final video. |
| Mix | `mix_oil.py` | Voice, plus a CC0 music bed placed so its beat drop lands on the hook, ducked under the voice. SFX are placed on picture events. Two-pass loudness normalisation, then muxed with the picture. |
| Cover | `make_cover_oil.py` | A 1080×1920 cover with the headline kept inside Instagram's 3:4 grid crop. |
| Finish | `finish_oil.sh` | Composite, mix and mux, then print the loudness and format checks. |

## The problems worth solving

- **Removing room echo without changing words.** An AI speech-restoration model (VoiceFixer) made the voice sound cleaner, but it rewrote the numbers: "5,000 se 7,500 km tak" came out as nonsense syllables. A video about numbers can't ship that. The classic DSP route (Lebart late-reverb suppression) was tuned instead. It was scored with SRMR, an objective reverb measure, and checked with a Whisper transcript diff so every word survived.
- **One timeline drives everything.** The tightened voice's phrase map is the single source of timing. Scene cuts, keyframes, caption word pops, SFX hits and the music's beat drop are all derived from it. Re-timing a line moves everything with it.
- **2D labels that stick to 3D objects.** While rendering, Blender projects each label's anchor object to camera space on every frame (`world_to_camera_view`). The compositor reads `labels.json`, so a label like "MIN" stays on the dipstick notch while the camera orbits.
- **Approve before the long render.** Cheap style frames → storyboard PDF → an animatic with the real voice, all from the same code. The overnight render only starts after the cut is approved.
- **Renders that survive interruptions.** Frames that already exist are skipped, so a crash or a sleep only costs the frame in progress. Scenes render to local disk and move to the synced folder once each is complete, because cloud folders time out on thousands of small writes.
- **Fixing the lip-sync export automatically.** The Adobe Character Animator export came out 96 px higher than the puppet artwork. The compositor finds the drawing's bounding box, re-seats it on the frame's bottom edge, and adds blinks on a schedule.
- **Everything centred on true centre.** Cards and captions shrink to fit and centre on x = 540, keeping clear of Instagram's UI safe zones.

## Quick start

Requirements: macOS on Apple Silicon (the GPU path uses Metal; other platforms need a different Cycles device), Blender 5.x, Python 3.10+, `ffmpeg`.

```bash
pip install -r requirements.txt
# assets (free; see assets/*CREDITS.txt): fonts → assets/fonts, HDRIs → assets/hdri, music → assets/music, SFX → assets/sfx
python3 tools/gba_vo_tighten.py raw_voice.wav keeps.json audio/vo_tight.wav
python3 tools/gba_dereverb.py audio/vo_tight.wav audio/vo_v3_75s_clean.wav 0.9 -22 40   # T60 s, floor dB, delay ms
./render_previews.sh /tmp/previews 12 35          # style frames for every scene
python3 compose_oil.py stills /tmp/previews       # composited stills
python3 make_storyboard.py frames/composite storyboard.pdf   # storyboard PDF for sign-off
python3 compose_oil.py animatic /tmp/previews     # animatic with the real voice
./render_anim_oil.sh 32 && ./finish_oil.sh        # overnight render, composite, mix → render/OilChange_final.mp4
```

Settings (environment variables): `BLENDER` (path to the Blender binary), `GBA_FONTS`, `GBA_HDRI`, `GBA_MUSIC`, `GBA_SFX` (asset folders), and `GBA_TMP` (scratch folder for frames). `STEP=6` renders every sixth frame for a quick motion test, and `NORENDER=1` builds the animation without rendering it.

The voice recording and the presenter's Character Animator puppet are not included. Render the avatar preview poses with `python3 avatar/make_avatar.py` (`--preview`, `--show <viseme>`) into `avatar/prev_*.png`, then put your Character Animator lip-sync PNG export in `avatar/export/`.

## Repo layout

```
blender/lib.py           materials, studio, HDRI lighting, rounded boxes, 3D text, curves
blender/props.py         generic props (plinths, text cards, arrows)
blender/car.py           parametric car body, wheels, glass, lights
blender/engine.py        engine block (+ turbo_rig.py: the cutaway turbo from an earlier explainer)
blender/scenes.py        studio and plinth presets shared between explainers
blender/props_oil.py     Oil Change props: booklet, dipstick, oil drop, odometer, calendar, towers, covered car
blender/oil_scenes.py    17 scene layouts + timings + 3D label anchors
blender/anim_oil.py      per-scene animation, resumable render, labels.json
blender/frame.py         one style frame per scene
compose_oil.py           2D layer: frame(t) → stills / animatic / final
mix_oil.py               voice + music + SFX → −14 LUFS master
make_storyboard.py       storyboard PDF
make_cover_oil.py        cover image
avatar/make_papa.py      the "Papa" cartoon (SVG), drawn in code
avatar/make_avatar.py    presenter cartoon, with layers named for Character Animator
script/                  phrase timings and caption chunks
tools/                   voice tightening and de-echo
```

## Credits

The HDRIs are from [Poly Haven](https://polyhaven.com) and the music and SFX are from Freesound via Openverse. All are CC0, and the details are in `assets/`. The fonts are Anton, Barlow Condensed and Montserrat (Google Fonts, OFL).

## License

MIT
