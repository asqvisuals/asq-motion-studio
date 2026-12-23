# ASQ Motion Studio

![ASQ Motion Studio](docs/banner.jpg)

**Initial source preview — Windows runtime not independently tested.** See [agent skill](SKILL.md).

**Code-generated 2D editorial motion graphics, UI choreography, procedural sound design, and audio-first narration sync — built for Windows.**

Zero paid APIs. Zero stock footage. Zero AI image generation. The included examples generate frames and procedural audio in Python. New creative projects require coding or an AI coding assistant.

## Included Capabilities
- **2D Motion & Typography (`skia-python` + `uharfbuzz`):** Anti-aliased vector graphics, paper-cut layering, masked clip reveals, tactile grain, damped spring physics, and `expo-out` decelerations.
- **Procedural Audio & Mastering (`numpy` + `soundfile` + FFmpeg):** Harmonic chord pads, risers, impacts, tactile UI clicks, adaptive speech ducking, audio-reactive envelopes, and `-14.0 LUFS` EBU R128 mastering.
- **Audio-First Narration Sync (Optional):** Local Kokoro-82M synthesis (`bm_george`, `am_adam`, `af_heart`, etc.) + FFmpeg→NumPy→`faster-whisper` word-level timestamp alignment (bypasses PyAV so it works cleanly on modern Python).
- **Automated Technical QA:** `ffprobe` stream checks, `ebur128` loudness/true-peak verification, blank/frozen frame detection, and visual contact sheet generation.
- **Custom 2D Agent Skills (`skills/`):** Art direction, asset QA, audio/Whisper sync, character animation principles, motion compositing, and sound design guidelines.
- **Runnable 2D Examples (`examples/`):**
  1. `01_ui_opening_5s/` — 5-second vertical SaaS opening with oversized cursor morph, spring physics, and frame-locked keystroke SFX.
  2. `02_editorial_2d_film/` — Minimal 2D paper-cut editorial motion demo (black, ivory, muted gold).

*Note: 3D/Blender rendering is intentionally excluded from this 2D-only edition.*

## Requirements (Windows 10/11)
- **Python 3.12+** (recommended via [`uv`](https://docs.astral.sh/uv/) or standard `python -m venv`)
- **FFmpeg & FFprobe** on `PATH` (e.g., `winget install Gyan.FFmpeg`)
- Standard Windows system fonts (`Segoe UI` / `Consolas` / `Georgia` — configurable via env vars)

Estimated hardware: 8 GB RAM minimum for simple projects, 16 GB recommended; dedicated GPU optional for the bundled CPU-based examples. Allow 10 GB free storage for dependencies and optional models. These are estimates, not benchmarked requirements.

## Quick Start (Windows PowerShell)
```powershell
# 1. Create isolated venv and install core 2D dependencies
.\setup_windows.ps1

# 2. Run the 5-second UI opening example
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\build_audio.py
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\render_opening.py

# 3. Run the 2D editorial demo
.\.venv\Scripts\python.exe .\examples\02_editorial_2d_film\render_editorial_demo.py
```

### Optional: Local Narration Setup
```powershell
.\setup_windows.ps1 -WithNarration
```
Set model paths via environment variables (never hardcoded):
- `ASQ_KOKORO_PYTHON` — optional separate Python executable with `kokoro-onnx`
- `ASQ_KOKORO_MODEL` — path to `kokoro-v1.0.onnx`
- `ASQ_KOKORO_VOICES` — path to `voices-v1.0.bin`
- `ASQ_FONT_BOLD` / `ASQ_FONT_REG` / `ASQ_FONT_MONO` / `ASQ_FONT_SERIF` — custom TTF font overrides

## License & Third-Party Notices
Original source code in this repository is released under the **MIT License** ([LICENSE](LICENSE)).
External dependencies, optional tools, and model weights are governed by their own licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Branding
The ASQ Visuals logo and banner are brand assets, not covered by the source-code MIT license.

## Output branding
All generated videos, images, captions and audio must be unbranded by default. Never add ASQ logos, watermarks, credits, end cards or promotional links to user outputs. Add only branding explicitly requested by the user. Repository branding and required source-code license notices are separate from rendered outputs.
