# Changelog

## Showcase update — 25 Dec 2026

- Five original polished motion examples covering science, historical editorial, mechanism kinematics, geographical data and business education.
- Curated gallery with compact MP4 previews, source files, and references. All five polished videos rendered and decoded in a Linux cloud environment; Windows retest pending.
- Existing quick-start examples and core modules unchanged.

## Preview Release (Local Review Candidate)
### Added
- `examples/03_enquiry_to_action_12s/` — third runnable technical demo (*"From enquiry to action"*, `12.0s`, `1080×1920`, `30 fps`, fictional enquiry data, procedural audio mastered below `-1.0 dBTP`).
- `docs/enquiry_to_action_preview.jpg` — compact labeled preview contact sheet for the third technical demo.
- `CHANGELOG.md` — release change log.

### Changed
- `setup_windows.ps1` — checks both `ffmpeg` and `ffprobe` explicitly, checks `$LASTEXITCODE` on every install step via `Invoke-Checked`, and fails loudly instead of reporting false success.
- `README.md` — replaced untested banner note with factual Windows 11 test record (`main` @ `a51c489b7e082d6272bb64904af4cc0e023c7e13`, 25 Dec 2026), documented silent vs. audio examples, exact commands for all three demos, beginner prerequisite checks, and troubleshooting steps.

### Fixed
- `examples/03_enquiry_to_action_12s/build_audio.py` — tuned `loudnorm=I=-14.0:TP=-2.8:LRA=10.0,alimiter=limit=0.68:level=false` so decoded AAC true peak stays well below `-1.0 dBTP` (verified `-2.5 dBFS`).
- `examples/03_enquiry_to_action_12s/render_demo.py` — clamped `alpha` inside `draw_check_mark()` and optically centered the `QUEUED` badge label and `H` monogram.
