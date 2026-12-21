# Plotmelo Infinity · Instant Edition

**A CPU-first, local pipeline for scripted 3D animated storytelling.**

Plotmelo turns a dialogue or structured JSON screenplay into a stylized animated film.
Its rasterizer is written in C++17; Python handles procedural sets, rigs, acting,
camera direction, French speech synthesis, phonetic lip sync, subtitles, sound design
and H.264/AAC video export. No paid video-generation API is required.

![Storyboard from the source-edition smoke test](docs/media/storyboard.png)

## What works today

- Text and JSON story inputs, procedural characters and environments.
- Camera framing, expressive poses, interactions, movement and scene continuity.
- French UPMC voices (Pierre and Jessica), via an externally acquired model.
- Rhubarb phonetic mouth cues; fallback amplitude-based mouth movement.
- Original procedural music or a user-supplied licensed soundtrack; generated effects.
- 30 FPS vertical videos, horizontal mode, previews, multiple output quality modes.
- Render caches and frame-level recovery, storyboards and audio/video QA reports.

This is a **source-only release candidate** based on the saved Instant edition of
2026-12-19, not a distribution of the complete historical portable studio.
The original render core is retained. The installer, dependency paths and default
soundtrack have been adjusted for source distribution. The full legacy Pocket TTS
runtime is not supported by this candidate; no pretrained weights, bundled executables,
personal transfer links or unverified song recordings are included.

## Quick start (Linux x86-64)

Python 3.12, g++ (C++17), FFmpeg with libx264/AAC and Rhubarb Lip Sync 1.14.0 are required.

```sh
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python plotmelo.py --build
```

Install FFmpeg and g++ from your OS package manager. Get Rhubarb from its
[official releases](https://github.com/DanielSWolf/rhubarb-lip-sync/releases),
extract the complete release outside the repository and set `RHUBARB` to its executable.
Download the UPMC ONNX model and JSON from the
[official model directory](https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR/upmc/medium)
after reviewing its model card and applicable voice/dataset terms. Put them in a
local directory, e.g. `models/`, or set `PM_MODEL_DIR` to that directory.

```sh
export RHUBARB=/path/to/rhubarb/rhubarb
python plotmelo.py --diagnostic
python plotmelo.py --exemple Duo --out Films/duo
python plotmelo.py --texte "Noé: Bonjour, bienvenue !" --out Films/hello
python plotmelo.py --scenario examples/Panne.json --mode apercu --out Films/preview
```

The example Duo produces a short 720×1280 MP4. Use `--horizontal` for landscape,
`--duree` for target duration, `--jobs 1` for limited hardware or `--musique /path/to/track`
for your own authorized audio. The requested duration may be exceeded to preserve
dialogue. The Ballons example requires separately obtained laughter samples
(see [third-party notices](docs/THIRD_PARTY.md)).
Keep the same output directory to reuse frame caches; change it after changing assets.

## Architecture

| Layer | Location |
|---|---|
| Input, story compilation, speech and timeline | `plotmelo.py`, `production.py`, `upmc.py` |
| Camera, acting, rig, motion smoothing | `Studio/` |
| Native CPU rasterizer | `Studio/jour.cpp` |
| Scene primitives and sound | `Infinity/` |
| Example screenplays | `examples/` |

Read [installation details](docs/SETUP.md), [roadmap](ROADMAP.md),
[contributing](CONTRIBUTING.md) and [third-party notices](docs/THIRD_PARTY.md).

## Verification

A local test with the recovered external runtime (Python 3.12.16, ONNX Runtime 1.23.2,
Rhubarb 1.14.0, locally compiled C++) produced 152 distinct reduced frames over
5.067 seconds at 720×1280, with no voice, framing or trajectory alerts.
A second local test produced 99 distinct reduced frames over 3.3 seconds in landscape (1280×720), also with no voice, framing or trajectory alerts.
This is not a guarantee of performance or full coverage on other machines.
Fresh installation from public package registries has not yet been tested.

## License

Proposed **GPL-3.0-or-later** for project-owned source, subject to the maintainer's
approval prior to publication. Third-party notices and separate licenses remain
applicable, including the OFL font. The external model and generated voice
recordings have separate rights. See [LICENSE](LICENSE) and
[third-party notices](docs/THIRD_PARTY.md).
