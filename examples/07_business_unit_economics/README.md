# Revenue to Profit

A 9.6-second, 1280×720 motion design demonstration. Ten engraved, extruded $10 tokens arrive in a revenue tray and are physically sorted into six cost tokens and four profit tokens. The example uses hypothetical USD values only: $100 revenue minus $60 total costs leaves $40 profit.

## Render

From the repository root after the standard Windows setup:

```powershell
.venv\Scripts\python.exe examples/07_business_unit_economics/render_demo.py
```

The file is written to `examples/07_business_unit_economics/output/Revenue-to-Profit.mp4`. The `--stills` flag writes six preview JPEGs instead of a full video.

The source uses the repository's motion helpers (spring/easing, font loading, deterministic grain, Skia surfaces) and audio engine (original synthesized chords, impacts, risers, clicks and stereo mixing), plus NumPy, Skia, soundfile and FFmpeg. All artwork and sound are generated locally; no model, API, stock media or additional downloads are required. The renderer was previewed with Space Grotesk, Manrope and DM Mono via the project's `ASQ_FONT_BOLD`, `ASQ_FONT_REG`, `ASQ_FONT_MONO` overrides; those optional fonts are not bundled. Standard Windows font fallbacks are provided. On macOS/Linux use the three font environment variables to select available TTF files.

The illustration is not financial advice. The amount shown as profit assumes total costs of $60.

## Polished showcase edition

```powershell
.venv\Scripts\python.exe examples/07_business_unit_economics/render_polished.py
```

Renders `output/Revenue-to-Profit-Polished.mp4`, featuring sculpted procedural medallions, recessed machined trays, directional studio light, and a final physical allocation with a proportional margin strip. Also uses `--stills` for previews. The original demo and its generated output remain separate.
