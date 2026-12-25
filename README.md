# ASQ Motion Studio

![ASQ Motion Studio](docs/banner.jpg)

An open-source Python toolkit for creating 2D motion graphics, animated interfaces, kinetic typography and editorial video with synchronized sound.

ASQ Motion Studio gives developers and creators deterministic, code-first building blocks for vertical and horizontal 2D video: Skia vector rendering, HarfBuzz text shaping, damped spring motion, procedural audio mastering, and automated technical QA. New video projects are authored in Python (directly or with a coding assistant).

## Motion showcase

![Five distinct films rendered with ASQ Motion Studio](docs/showcase/gallery.jpg)

Five original short films, built from code with the same motion and audio building blocks. Click a film to watch its MP4 preview, or open its example folder to reproduce the full 720p render.

| Film | Style | Watch | Source |
|---|---|---|---|
| **Light, recombined** | Science / optics | [▶ MP4 · 10.0s](docs/showcase/light-recombined.mp4) | [Python example](examples/04_light_and_colour/) |
| **A message without a messenger** | History / editorial | [▶ MP4 · 10.8s](docs/showcase/the-telegraph.mp4) | [Python example](examples/05_historical_telegraph/) |
| **A spin becomes a step** | Engineering / mechanism | [▶ MP4 · 11.4s](docs/showcase/geneva-drive.mp4) | [Python example](examples/06_information_geneva_drive/) |
| **Below Everest** | Data storytelling / geography | [▶ MP4 · 10.5s](docs/showcase/below-everest.mp4) | [Python example](examples/08_ocean_depth_atlas/) |
| **Revenue is not profit** | Business / education | [▶ MP4 · 9.6s](docs/showcase/revenue-to-profit.mp4) | [Python example](examples/07_business_unit_economics/) |

All five are original procedural artwork with synchronized sound. The compact 540p previews are included so you can inspect the results without installing the toolkit. The runnable examples generate 1280 × 720, 30 fps MP4 files.

After completing the setup below, run any selected example from the repository root. For example:

```powershell
.\.venv\Scripts\python.exe .\examples\04_light_and_colour\render_polished.py
```

See each example's README for fonts and factual references. The five showcase films were rendered and fully decoded in a Linux cloud environment; their Windows compatibility has not yet been independently retested.

## Features

- **2D Motion & Typography** (`skia-python` + `uharfbuzz`): Anti-aliased vector drawing, masked clip reveals, paper-cut layering, procedural grain, damped spring physics, and exponential decelerations (`src/asq_motion_studio/motion_helpers.py`).
- **Procedural Audio & Mastering** (`numpy` + `soundfile` + FFmpeg): Harmonic chord pads, risers, impacts, tactile UI clicks, percussion pulses, adaptive speech ducking, audio-reactive envelopes, and EBU R128 loudness mastering (`src/asq_motion_studio/audio_engine.py`).
- **Automated Technical QA** (`ffprobe` + `ebur128` + OpenCV + Pillow): Stream checks, A/V duration drift detection, loudness/true-peak verification, blank/frozen frame sampling, and labeled contact sheets (`src/asq_motion_studio/qa_inspector.py`).
- **Agent Guidance (`skills/`):** Root [SKILL.md](SKILL.md) plus six focused 2D skills covering art direction, asset QA, audio/Whisper sync, character animation principles, motion compositing, and sound design.
- **Zero Paid APIs:** Runs locally on CPU using open-source packages and standard system fonts. 3D/Blender rendering is intentionally excluded from this 2D-only edition.

## Quick Start

### Prerequisites (Windows 10/11)

- **Python 3.12+** (recommended with [`uv`](https://docs.astral.sh/uv/), or standard `python -m venv`)
- **FFmpeg and FFprobe** on `PATH` (for example: `winget install Gyan.FFmpeg`, then open a new PowerShell window)
- Standard Windows system fonts (`Segoe UI`, `Consolas`, `Georgia`), or custom TTF files via `ASQ_FONT_*` environment variables

Confirm your tools are available before setup:

```powershell
python --version
ffmpeg -version
ffprobe -version
```

### Setup

```powershell
.\setup_windows.ps1
```

`setup_windows.ps1` verifies both `ffmpeg` and `ffprobe` are on `PATH`, creates an isolated `.venv`, installs dependencies from `requirements.txt`, and exits non-zero if any step fails.

## Quick-start technical examples

| Demo | Duration | Audio | Command Sequence | Output Path |
|---|---|---|---|---|
| **UI Opening** (`examples/01_ui_opening_5s/`) | `5.0s` | Stereo AAC | Build audio + render | `examples/01_ui_opening_5s/output/ChatGPT-Opening-5s.mp4` |
| **Editorial 2D Peel** (`examples/02_editorial_2d_film/`) | `4.0s` | Silent by design | Render only | `examples/02_editorial_2d_film/output/editorial_2d_demo.mp4` |
| **From enquiry to action** (`examples/03_enquiry_to_action_12s/`) | `12.0s` | Stereo AAC | Build audio + render | `examples/03_enquiry_to_action_12s/output/From-Enquiry-To-Action-12s.mp4` |

### 1. UI Opening (`5.0s`, with audio)

Oversized cursor morphing into a composer interface, spring-driven workspace expansion, and frame-locked keystroke sound effects.

```powershell
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\build_audio.py
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\render_opening.py
```

### 2. Editorial 2D Peel (`4.0s`, silent by design)

Diagonal ivory paper-cut peel over dark ground with procedural grain and serif kinetic typography.

```powershell
.\.venv\Scripts\python.exe .\examples\02_editorial_2d_film\render_editorial_demo.py
```

### 3. From enquiry to action (`12.0s`, with audio)

Technical demo showing a fictional enquiry morphing into a structured client record and vertical workflow rail with synchronized procedural audio.

![Technical demo preview](docs/enquiry_to_action_preview.jpg)

```powershell
.\.venv\Scripts\python.exe .\examples\03_enquiry_to_action_12s\build_audio.py
.\.venv\Scripts\python.exe .\examples\03_enquiry_to_action_12s\render_demo.py
```

Add `--proof` to `render_demo.py` to render only the 3-second morph transition proof (`2.0s`–`5.0s`) to `examples/03_enquiry_to_action_12s/output/proof_transition_3s.mp4` (silent).

## Project Structure

```text
asq-motion-studio/
├── README.md
├── CHANGELOG.md
├── LICENSE
├── THIRD_PARTY_NOTICES.md
├── SKILL.md
├── pyproject.toml
├── requirements.txt
├── requirements-narration.txt
├── setup_windows.ps1
├── docs/
│   ├── banner.jpg
│   ├── banner.svg
│   ├── enquiry_to_action_preview.jpg
│   └── showcase/               # Curated, compact playable MP4 previews
├── src/asq_motion_studio/
│   ├── __init__.py
│   ├── motion_helpers.py
│   ├── audio_engine.py
│   ├── narration_sync.py
│   └── qa_inspector.py
├── skills/
│   ├── asq-art-direction/SKILL.md
│   ├── asq-asset-qa/SKILL.md
│   ├── asq-audio-whisper-sync/SKILL.md
│   ├── asq-character-animation/SKILL.md
│   ├── asq-motion-compositing/SKILL.md
│   └── asq-sound-design/SKILL.md
└── examples/
    ├── 01_ui_opening_5s/
    │   ├── build_audio.py
    │   └── render_opening.py
    ├── 02_editorial_2d_film/
    │   └── render_editorial_demo.py
    ├── 03_enquiry_to_action_12s/
    ├── 04_light_and_colour/
    ├── 05_historical_telegraph/
    ├── 06_information_geneva_drive/
    ├── 07_business_unit_economics/
    └── 08_ocean_depth_atlas/
```

## Compatibility

- **Validated Environment:** Windows 11, Python `3.12.16` (via `uv` into `.venv`), FFmpeg `8.1`, and FFprobe `8.1` on 25 Dec 2026.
  - The two original demos (`01_ui_opening_5s`, `02_editorial_2d_film`) passed at commit `a51c489b7e082d6272bb64904af4cc0e023c7e13`.
  - The third technical demo (`03_enquiry_to_action_12s`) passed in the local release candidate (`-15.0 LUFS`, `-2.5 dBFS` true peak).
- **Showcase render check:** Five polished example films were rendered and fully decoded on Linux using the core Python dependencies and FFmpeg; tested with installed TTF font overrides. This does not establish full platform compatibility.
- **Untested:** Optional narration (`-WithNarration`, Kokoro-82M weights, and `faster-whisper`), macOS, and the new showcase films on Windows.

## Optional Narration

Local text-to-speech and offline word-level timestamp alignment (`src/asq_motion_studio/narration_sync.py`) are available as an optional install using Kokoro-82M (`kokoro-onnx`) and `faster-whisper` (FFmpeg PCM decode into NumPy, bypassing PyAV).

```powershell
.\setup_windows.ps1 -WithNarration
```

Model weights are not bundled. Configure paths via environment variables:

- `ASQ_KOKORO_PYTHON` — optional separate Python interpreter with `kokoro-onnx`
- `ASQ_KOKORO_MODEL` — path to `kokoro-v1.0.onnx`
- `ASQ_KOKORO_VOICES` — path to `voices-v1.0.bin`
- `ASQ_FONT_BOLD` / `ASQ_FONT_REG` / `ASQ_FONT_MONO` / `ASQ_FONT_SERIF` — custom TTF font overrides

## Troubleshooting

- **`ffmpeg` or `ffprobe` missing:** install FFmpeg (`winget install Gyan.FFmpeg`), open a new PowerShell session so `PATH` updates, and re-run `.\setup_windows.ps1`.
- **Execution policy blocks `setup_windows.ps1`:** inspect the script first, review Microsoft's [about_Execution_Policies](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies) documentation, or run the `uv` / `python -m venv` installation commands directly.
- **Missing audio error in Example 3:** run `examples\03_enquiry_to_action_12s\build_audio.py` before running `render_demo.py` (or pass `--proof` for the silent 3-second transition proof).
- **Install failure:** check the failing step name and exit code reported by `setup_windows.ps1`, remove `.venv` if partially created, and re-run after resolving the issue.

## License & Contributing

MIT-licensed source code; ASQ Visuals brand assets are excluded from the code license.

- Source license: [LICENSE](LICENSE)
- External dependencies & model notices: [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- Release history: [CHANGELOG.md](CHANGELOG.md)

Contributions, bug reports, and documentation improvements are welcome via pull request. Please keep generated output folders, virtual environments, model weights, credentials, and personal paths out of commits. Only small, intentionally curated preview media belongs in `docs/showcase/`.
