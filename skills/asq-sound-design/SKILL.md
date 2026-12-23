---
name: asq-sound-design
description: Procedural cinematic music, harmonic chord pads, risers, impacts, mechanical foley, stereo panning, automatic speech ducking, audio-reactive envelopes, and -14.0 LUFS mastering for ASQ Studio.
---

# ASQ Procedural Sound Design

## Working Module (`src/asq_motion_studio/audio_engine.py`)
- `synth_chord_pad(duration_s, freqs, gain)` — lush stereo harmonic drone/pad
- `synth_riser(duration_s, f_start, f_end, gain)` — tension sweep into reveals
- `synth_impact(duration_s, gain)` — sub-bass cinematic boom + crisp transient
- `synth_mechanical_click(seed, gain)` — tactile UI/switch/mechanical foley
- `synth_percussion_pulse(duration_s, bpm, gain)` — rhythmic kick pulse
- `mix_stereo(base, overlay, start_s, pan)` — spatial stereo placement (`-1..+1`)
- `duck_music_under_speech(music, speech_mono, duck_db=-9.0)` — smooth automatic ducking
- `compute_audio_reactive_envelope(wav_path, fps=30)` — normalized `[0..1]` RMS curve for visuals
- `master_to_lufs(in_wav, out_wav, target_lufs=-14.0)` — FFmpeg `loudnorm` `48 kHz` stereo

## Rules
- Tie every major riser, impact, and mechanical click to an exact visible frame event.
- Always leave headroom (`true peak ≤ -1.0 dBFS`) and duck music clearly beneath narration.
