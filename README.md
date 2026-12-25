# ASQ Motion Studio

![ASQ Motion Studio](docs/banner.jpg)

**Tested preview release (Windows 11 core workflow).** The two original examples (`01_ui_opening_5s`, `02_editorial_2d_film`) passed on Windows 11 with Python `3.12.16` and FFmpeg `8.1` at commit `a51c489b7e082d6272bb64904af4cc0e023c7e13` on 25 Dec 2026; the third technical demo (`03_enquiry_to_action_12s`) was tested in the local release candidate. Optional narration (`-WithNarration`, Kokoro-82M weights, and `faster-whisper`) was **not** tested in that run. Support for macOS, Linux, or other configurations has not been verified. See [agent skill](SKILL.md) and [CHANGELOG.md](CHANGELOG.md).

**Code-generated 2D editorial motion graphics, UI choreography, procedural sound design, and optional audio-first narration sync — built for Windows.**

Zero paid APIs. Zero stock footage. Zero AI image generation. The included examples generate frames and procedural audio in Python. New creative projects require coding or an AI coding assistant.

## Included Capabilities
- **2D Motion & Typography (`skia-python` + `uharfbuzz`):** Anti-aliased vector graphics, paper-cut layering, masked clip reveals, tactile grain, damped spring physics, and `expo-out` decelerations.
- **Procedural Audio & Mastering (`numpy` + `soundfile` + FFmpeg):** Harmonic chord pads, risers, impacts, tactile UI clicks, adaptive speech ducking, audio-reactive envelopes, and `-14.0 LUFS` EBU R128 mastering.
- **Audio-First Narration Sync (Optional / Not Tested in Preview Run):** Local Kokoro-82M synthesis + FFmpeg→NumPy→`faster-whisper` word-level timestamp alignment.
- **Automated Technical QA:** `ffprobe` stream checks, `ebur128` loudness/true-peak verification, blank/frozen frame detection, and visual contact sheet generation.
- **Custom 2D Agent Skills (`skills/`):** Art direction, asset QA, audio/Whisper sync, character animation principles, motion compositing, and sound design guidelines.

## Runnable Technical Demos (`examples/`)
| Example | Duration | Audio | Description |
|---|---|---|---|
| `01_ui_opening_5s/` | `5.0s` | **Yes** (`aac`, stereo) | Vertical UI cursor morph, spring physics, and frame-locked keystroke SFX. |
| `02_editorial_2d_film/` | `4.0s` | **No** (silent by design) | Minimal 2D paper-cut diagonal peel with tactile grain and serif typography. |
| `03_enquiry_to_action_12s/` | `12.0s` | **Yes** (`aac`, stereo) | Technical demo: fictional enquiry morphing into a structured client record and workflow rail (`docs/enquiry_to_action_preview.jpg`). |

![From enquiry to action technical demo preview](docs/enquiry_to_action_preview.jpg)

*Note: 3D/Blender rendering is intentionally excluded from this 2D-only edition.*

## Requirements (Windows 10/11)
- **Python 3.12+** (recommended via [`uv`](https://docs.astral.sh/uv/) or standard `python -m venv`)
- **FFmpeg and FFprobe** on `PATH` (install with `winget install Gyan.FFmpeg`, then reopen PowerShell)
- Standard Windows system fonts (`Segoe UI` / `Consolas` / `Georgia` — overridable via `ASQ_FONT_*` env vars)

Verify prerequisites before running setup:
```powershell
python --version
ffmpeg -version
ffprobe -version
```

## Quick Start (Windows PowerShell)
```powershell
# 1. Create isolated .venv and install core 2D dependencies
#    The script fails loudly with a non-zero exit code if any install step fails.
.\setup_windows.ps1

# 2. Example 1 — 5-second UI opening (with audio)
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\build_audio.py
.\.venv\Scripts\python.exe .\examples\01_ui_opening_5s\render_opening.py

# 3. Example 2 — 4-second 2D editorial peel (silent by design)
.\.venv\Scripts\python.exe .\examples\02_editorial_2d_film\render_editorial_demo.py

# 4. Example 3 — 12-second "From enquiry to action" technical demo (with audio)
.\.venv\Scripts\python.exe .\examples\03_enquiry_to_action_12s\build_audio.py
.\.venv\Scripts\python.exe .\examples\03_enquiry_to_action_12s\render_demo.py
```

*(Tip: append `--proof` to `render_demo.py` to render only the 3-second morph transition proof from `2.0s` to `5.0s`.)*

### Optional: Local Narration Setup (Not Verified in Preview Test)
```powershell
.\setup_windows.ps1 -WithNarration
```
Set model paths via environment variables (never hardcoded):
- `ASQ_KOKORO_PYTHON` — optional separate Python executable with `kokoro-onnx`
- `ASQ_KOKORO_MODEL` — path to `kokoro-v1.0.onnx`
- `ASQ_KOKORO_VOICES` — path to `voices-v1.0.bin`
- `ASQ_FONT_BOLD` / `ASQ_FONT_REG` / `ASQ_FONT_MONO` / `ASQ_FONT_SERIF` — custom TTF font overrides

### Troubleshooting Setup
- **`ffmpeg` or `ffprobe` not found:** run `winget install Gyan.FFmpeg` and open a **new** PowerShell window so `PATH` refreshes.
- **Script execution policy error:** inspect `setup_windows.ps1` first, review Microsoft's [about_Execution_Policies](https://learn.microsoft.com/powershell/module/microsoft.powershell.core/about/about_execution_policies) documentation, or run the individual `uv` / `python -m venv` commands manually instead of relaxing global or user execution policy.
- **Install failure:** read the step name and exit code printed by `setup_windows.ps1`, delete `.venv` if partially created, and re-run after resolving network or Python errors.

## License & Third-Party Notices
Original source code in this repository is released under the **MIT License** ([LICENSE](LICENSE)).
External dependencies, optional tools, and model weights are governed by their own licenses — see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

## Branding
The ASQ Visuals logo and banner are brand assets, not covered by the source-code MIT license.

## Output Branding
All generated videos, images, captions, and audio must be unbranded by default. Never add ASQ logos, watermarks, credits, end cards, or promotional links to user outputs. Add only branding explicitly requested by the user.
