"""Reusable procedural audio, music, foley, ducking & audio-reactive engine for ASQ Studio."""
from __future__ import annotations

import subprocess
from pathlib import Path
from typing import List, Sequence, Tuple

import numpy as np
import soundfile as sf

SR = 48000


def _env_ad(n: int, attack_s: float, decay_s: float) -> np.ndarray:
    t = np.arange(n, dtype=np.float64) / SR
    a = np.clip(t / max(1e-5, attack_s), 0.0, 1.0)
    d = np.exp(-np.maximum(0.0, t - attack_s) / max(1e-5, decay_s))
    return a * d


def synth_chord_pad(duration_s: float, freqs: Sequence[float] = (110.0, 164.81, 196.0, 246.94), gain: float = 0.16) -> np.ndarray:
    """Warm stereo ambient harmonic pad."""
    n = int(duration_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    env = np.clip(t / 0.45, 0.0, 1.0) * np.clip((duration_s - t) / 0.55, 0.0, 1.0)
    l = np.zeros(n, dtype=np.float64)
    r = np.zeros(n, dtype=np.float64)
    for i, f in enumerate(freqs):
        l += np.sin(2.0 * np.pi * f * t + i * 0.3)
        r += np.sin(2.0 * np.pi * (f * 1.0025) * t + i * 0.7)
    scale = gain / max(1, len(freqs))
    return np.stack([l * env * scale, r * env * scale], axis=1)


def synth_riser(duration_s: float, f_start: float = 110.0, f_end: float = 660.0, gain: float = 0.24) -> np.ndarray:
    n = int(duration_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = f_start * ((f_end / max(1.0, f_start)) ** (t / max(1e-5, duration_s)))
    sig = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * ((t / max(1e-5, duration_s)) ** 2.2) * gain
    return np.stack([sig * 0.92, sig], axis=1)


def synth_impact(duration_s: float = 0.9, gain: float = 0.75, seed: int = 7) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(duration_s * SR)
    t = np.arange(n, dtype=np.float64) / SR
    f = 130.0 * np.exp(-t * 8.0) + 34.0
    sub = np.sin(2.0 * np.pi * np.cumsum(f) / SR) * _env_ad(n, 0.005, 0.32)
    click = rng.normal(0.0, 1.0, n) * _env_ad(n, 0.001, 0.03) * 0.32
    sig = (sub + click) * gain
    return np.stack([sig, sig], axis=1)


def synth_mechanical_click(seed: int = 1, gain: float = 0.30) -> np.ndarray:
    rng = np.random.default_rng(seed)
    n = int(0.08 * SR)
    t = np.arange(n, dtype=np.float64) / SR
    sig = (rng.normal(0.0, 1.0, n) * _env_ad(n, 0.001, 0.009) + 0.5 * np.sin(2.0 * np.pi * 2200 * t) * _env_ad(n, 0.001, 0.006)) * gain
    return np.stack([sig * 0.9, sig], axis=1)


def synth_percussion_pulse(duration_s: float, bpm: float = 110.0, gain: float = 0.35) -> np.ndarray:
    n = int(duration_s * SR)
    out = np.zeros((n, 2), dtype=np.float64)
    beat_s = 60.0 / bpm
    t_b = 0.0
    k_len = int(0.18 * SR)
    tk = np.arange(k_len, dtype=np.float64) / SR
    kick = np.sin(2.0 * np.pi * np.cumsum(95.0 * np.exp(-tk * 18.0) + 42.0) / SR) * _env_ad(k_len, 0.003, 0.055) * gain
    while t_b < duration_s:
        i0 = int(t_b * SR)
        m = min(k_len, n - i0)
        out[i0:i0 + m, 0] += kick[:m]
        out[i0:i0 + m, 1] += kick[:m]
        t_b += beat_s
    return out


def mix_stereo(base: np.ndarray, overlay: np.ndarray, start_s: float = 0.0, pan: float = 0.0) -> np.ndarray:
    """Mix overlay onto base stereo buffer at start_s with pan in [-1, 1]."""
    out = base.copy()
    i0 = max(0, int(start_s * SR))
    if i0 >= len(out):
        return out
    m = min(len(overlay), len(out) - i0)
    gl = 0.5 * (1.0 - max(-1.0, min(1.0, pan))) * 2.0
    gr = 0.5 * (1.0 + max(-1.0, min(1.0, pan))) * 2.0
    out[i0:i0 + m, 0] += overlay[:m, 0] * min(1.0, gl)
    out[i0:i0 + m, 1] += overlay[:m, 1] * min(1.0, gr)
    return out


def duck_music_under_speech(music: np.ndarray, speech_mono: np.ndarray, duck_db: float = -9.0) -> np.ndarray:
    """Smoothly duck music whenever speech energy is active."""
    m_len = min(len(music), len(speech_mono))
    win = int(SR * 0.05)
    env = np.convolve(np.abs(speech_mono[:m_len]), np.ones(win) / win, mode="same")
    active = np.clip((env - 0.015) / 0.045, 0.0, 1.0)
    att = 10.0 ** (duck_db / 20.0)
    gain = 1.0 - active * (1.0 - att)
    out = music.copy()
    out[:m_len] *= gain[:, None]
    return out


def compute_audio_reactive_envelope(wav_path: Path, fps: int = 30) -> List[float]:
    """Return normalized [0..1] RMS energy values sampled at exact video FPS."""
    data, sr = sf.read(str(wav_path), dtype="float32")
    mono = data.mean(axis=1) if data.ndim > 1 else data
    hop = max(1, int(sr / fps))
    vals = [float(np.sqrt(np.mean(mono[i:i + hop] ** 2))) for i in range(0, len(mono), hop)]
    peak = max(vals) if vals else 1.0
    return [round(v / max(1e-6, peak), 4) for v in vals]


def master_to_lufs(in_wav: Path, out_wav: Path, target_lufs: float = -14.0, sr: int = 48000) -> Path:
    cmd = [
        "ffmpeg", "-y", "-v", "error", "-i", str(in_wav),
        "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11",
        "-ar", str(sr), "-ac", "2", str(out_wav),
    ]
    subprocess.run(cmd, check=True, shell=False)
    return out_wav
