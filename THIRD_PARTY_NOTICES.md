# Third-Party Notices

This package contains **only** original ASQ Motion Studio 2D source code and custom agent skill documentation. No third-party binaries, model weights, proprietary fonts, or restricted libraries are redistributed inside this archive.

## External Runtime Dependencies (Installed Separately via PyPI / System)
| Package / Tool | License | Usage | Source |
|---|---|---|---|
| `numpy` | BSD-3-Clause | Arrays, DSP audio synthesis, grain | https://numpy.org |
| `scipy` | BSD-3-Clause | Signal processing helpers | https://scipy.org |
| `skia-python` | BSD-3-Clause | 2D vector & typography rendering | https://github.com/kyamagu/skia-python |
| `uharfbuzz` | Apache-2.0 | OpenType text shaping & metrics | https://github.com/harfbuzz/uharfbuzz |
| `opencv-python-headless` | Apache-2.0 | Frame QA checks (blank/frozen detection) | https://github.com/opencv/opencv-python |
| `Pillow` | MIT-CMU | Contact sheet assembly | https://python-pillow.org |
| `soundfile` | BSD-3-Clause | WAV read/write | https://github.com/bastibe/python-soundfile |
| `FFmpeg` / `FFprobe` | LGPL-2.1+ / GPL-2.0+ (depends on build) | Video encoding, PCM decode, EBU R128 loudness | https://ffmpeg.org |

## Optional Narration Dependencies (Not Bundled)
| Package / Model | License | Notes |
|---|---|---|
| `kokoro-onnx` | MIT | Python inference wrapper |
| Kokoro-82M weights (`kokoro-v1.0.onnx`) | Apache-2.0 | Download separately from official release |
| `faster-whisper` | MIT | Local offline word-level alignment |

## Recommended Companion Agent Skills (Referenced, Not Bundled)
Install separately from their official repositories if desired:
- **Cinetic Studio v3** (MIT License) — https://github.com/Leonxlnx/cinetic
- **UI Animation** (MIT License) — https://github.com/mblode/agent-skills/tree/main/skills/ui-animation

## Restricted / Excluded Items
- **Windows System Fonts** (`segoeuib.ttf`, `segoeui.ttf`, `consolab.ttf`, `georgiab.ttf`) are **not** bundled; scripts reference your installed OS fonts or `ASQ_FONT_*` overrides.
- **Remotion** is **not** bundled (separate commercial license required for companies above solo/small thresholds: https://www.remotion.dev/license).
- **Blender / 3D assets** are intentionally excluded from this 2D edition.
