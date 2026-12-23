"""Portable audio-first Kokoro-82M narration + FFmpeg->NumPy->faster-whisper word-level sync.

All model and Python paths are resolved via environment variables or standard user cache
locations — zero hardcoded user-specific paths.
"""
from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List

import numpy as np


def _default_kokoro_paths() -> tuple[str, Path, Path]:
    py_exe = os.environ.get("ASQ_KOKORO_PYTHON", sys.executable)
    cache_root = Path(os.environ.get("ASQ_TTS_CACHE", str(Path.home() / ".cache" / "asq-tts")))
    model = Path(os.environ.get("ASQ_KOKORO_MODEL", str(cache_root / "models" / "kokoro-v1.0.onnx")))
    voices = Path(os.environ.get("ASQ_KOKORO_VOICES", str(cache_root / "voices" / "voices-v1.0.bin")))
    return py_exe, model, voices


def synthesize_kokoro(
    text: str,
    out_wav: Path,
    voice: str = "bm_george",
    speed: float = 1.0,
) -> Path:
    """Synthesize commercial-safe Apache 2.0 Kokoro-82M narration to WAV."""
    py_exe, model_path, voices_path = _default_kokoro_paths()
    if not model_path.exists() or not voices_path.exists():
        raise FileNotFoundError(
            f"Kokoro model files not found.\n  Model:  {model_path}\n  Voices: {voices_path}\n"
            "Download official Kokoro-82M ONNX weights and set ASQ_KOKORO_MODEL / ASQ_KOKORO_VOICES."
        )

    out_wav.parent.mkdir(parents=True, exist_ok=True)
    helper = out_wav.with_name("_asq_kokoro_tmp.py")
    code = f"""
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
k = Kokoro({json.dumps(str(model_path))}, {json.dumps(str(voices_path))})
samples, sr = k.create({json.dumps(text)}, voice={json.dumps(voice)}, speed={float(speed)}, lang='en-us')
samples = np.asarray(samples, dtype=np.float32)
peak = float(np.max(np.abs(samples))) if len(samples) else 1.0
if peak > 0:
    samples = samples * (0.89 / peak)
sf.write({json.dumps(str(out_wav))}, samples, sr)
"""
    helper.write_text(code, encoding="utf-8")
    try:
        subprocess.run([py_exe, str(helper)], check=True, shell=False)
    finally:
        helper.unlink(missing_ok=True)
    return out_wav


def align_words_offline(
    wav_path: Path,
    out_json: Path,
    model_name: str = "small.en",
    local_files_only: bool = True,
) -> Dict[str, Any]:
    """Extract word-level timestamps via FFmpeg PCM decode -> NumPy -> faster-whisper (bypasses PyAV)."""
    from faster_whisper import WhisperModel

    ff_cmd = [
        "ffmpeg", "-nostdin", "-v", "error", "-i", str(wav_path),
        "-f", "f32le", "-acodec", "pcm_f32le", "-ar", "16000", "-ac", "1", "-",
    ]
    raw = subprocess.run(ff_cmd, capture_output=True, check=True, shell=False).stdout
    audio = np.frombuffer(raw, dtype=np.float32)

    model = WhisperModel(model_name, device="cpu", compute_type="int8", local_files_only=local_files_only)
    segs, _ = model.transcribe(audio, word_timestamps=True)
    words: List[Dict[str, Any]] = []
    for s in segs:
        for w in (s.words or []):
            words.append({
                "word": w.word.strip(),
                "start": round(float(w.start), 3),
                "end": round(float(w.end), 3),
            })

    payload = {
        "model": model_name,
        "duration_s": round(float(len(audio) / 16000.0), 3),
        "word_count": len(words),
        "words": words,
    }
    out_json.parent.mkdir(parents=True, exist_ok=True)
    out_json.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload
