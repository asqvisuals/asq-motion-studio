---
name: asq-audio-whisper-sync
description: Audio-first Kokoro-82M narration, local faster-whisper word-level timestamp alignment, procedural foley, and -14.0 LUFS mastering for user projects.
---

# ASQ Audio & Whisper Word Sync

## Workflow (Mandatory Audio-First)
1. **Generate narration first:** Use local Apache 2.0 **Kokoro-82M** (`bm_george` default, optional narration environment) as coherent conversational phrasing (not choppy isolated sentences).
2. **Measure exact timestamps:** Use either 20ms RMS pause valleys (`assets/narration_timing.json`) **or** optional local **`faster-whisper 1.2.1`** (`small.en` cached locally, `word_timestamps=True`) to generate `assets/narration_words.json` ($0, offline).
3. **Lock visuals to real audio:** Anchor every scene cut, visual punchline, kinetic caption, and foley SFX directly to measured word/pause timestamps — never force speech into arbitrary fixed durations.
4. **Master to `-14.0 LUFS`:** `48 kHz` stereo WAV, true peak `≤ -1.5 dBFS`, music supporting (never masking) voice.
5. **Commercial safety:** Never use `edge-tts` or paid TTS APIs.
