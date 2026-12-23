"""Tactile mechanical keyboard transients + sub-bass morph swell + logo lock chime
for the 5.0-second unofficial ChatGPT SaaS commercial opening (48 kHz stereo, -14.0 LUFS).
"""
import math
import subprocess
from pathlib import Path
import numpy as np
import soundfile as sf

PROJ = Path(__file__).resolve().parent
ASSETS = PROJ / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
OUT_WAV = ASSETS / "master_audio_opening_5s.wav"

SR = 48000
DUR = 5.0
N = int(SR * DUR)
t = np.linspace(0.0, DUR, N, endpoint=False, dtype=np.float64)
rng = np.random.default_rng(909)


def smoothstep(x, a, b):
    u = np.clip((x - a) / max(1e-6, b - a), 0.0, 1.0)
    return u * u * (3.0 - 2.0 * u)


def place(buf, t0, sig, pan=0.0, gain=1.0):
    i0 = int(round(t0 * SR))
    if i0 < 0 or i0 >= N:
        return
    i1 = min(N, i0 + len(sig))
    s = sig[: i1 - i0] * gain
    gl = math.sqrt(0.5 * (1.0 - max(-1.0, min(1.0, pan))))
    gr = math.sqrt(0.5 * (1.0 + max(-1.0, min(1.0, pan))))
    buf[i0:i1, 0] += s * gl
    buf[i0:i1, 1] += s * gr


def synth_keystroke(pitch_mul=1.0):
    """Crisp luxury laptop/mechanical thock — short, tactile, zero harshness."""
    dur = 0.055
    lt = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    thock = np.sin(2.0 * np.pi * (165.0 * pitch_mul) * lt) * np.exp(-lt * 88.0) * 0.60
    click = rng.normal(0.0, 1.0, len(lt)) * np.exp(-lt * 290.0) * 0.35
    tick = np.sin(2.0 * np.pi * (2100.0 * pitch_mul) * lt) * np.exp(-lt * 240.0) * 0.14
    return (thock + click + tick) * 0.85


def synth_send_thud():
    dur = 0.32
    lt = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    f = 190.0 * np.exp(-lt * 18.0) + 52.0
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    click = rng.normal(0.0, 1.0, len(lt)) * np.exp(-lt * 320.0) * 0.18
    return np.sin(ph) * (1.0 - np.exp(-lt * 400.0)) * np.exp(-lt * 11.0) * 0.80 + click


def synth_riser(dur=0.65):
    lt = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    u = lt / dur
    env = (u ** 1.8) * (1.0 - smoothstep(u, 0.90, 1.0))
    f = 95.0 * (4.2 ** u)
    ph = 2.0 * np.pi * np.cumsum(f) / SR
    noise = np.convolve(rng.normal(0.0, 1.0, len(lt)), np.ones(12) / 12.0, mode="same")
    return (np.sin(ph) * 0.45 + noise * 0.25) * env


def synth_logo_hit():
    dur = 1.4
    lt = np.linspace(0.0, dur, int(SR * dur), endpoint=False)
    sub = np.sin(2.0 * np.pi * 55.0 * lt) * (1.0 - np.exp(-lt * 180.0)) * np.exp(-lt * 2.4) * 0.65
    chord = (
        np.sin(2.0 * np.pi * 220.0 * lt) * 0.25
        + np.sin(2.0 * np.pi * 329.63 * lt) * 0.22
        + np.sin(2.0 * np.pi * 440.0 * lt) * 0.18
        + np.sin(2.0 * np.pi * 523.25 * lt) * 0.15
    ) * (1.0 - np.exp(-lt * 160.0)) * np.exp(-lt * 2.8)
    return (sub + chord) * 0.85


mix = np.zeros((N, 2), dtype=np.float64)

# Subtle dark ambient tension drone
drone_env = smoothstep(t, 0.0, 0.35) * (1.0 - smoothstep(t, 4.45, 5.0))
drone = np.sin(2.0 * np.pi * 55.0 * t) * 0.18 + np.sin(2.0 * np.pi * 110.0 * t) * 0.07
mix[:, 0] += drone * drone_env
mix[:, 1] += drone * drone_env

# Cursor-to-composer magnetic snap at 0.82s
place(mix, 0.82, synth_send_thud(), 0.0, 0.55)

# EXACT frame-synced tactile keystroke timings matching render_opening_5s.py!
KEY_TIMES = [1.28, 1.40, 1.51, 1.62, 1.76, 1.88, 1.99, 2.13]  # W h a t ' ' i f ?
for idx, kt in enumerate(KEY_TIMES):
    place(mix, kt, synth_keystroke(0.94 + idx * 0.025), -0.08 + 0.02 * idx, 0.62)

# Enter / send press & shared-element expansion at 2.48s
place(mix, 2.48, synth_send_thud(), 0.0, 0.82)
place(mix, 2.52, synth_riser(0.55), 0.0, 0.42)

# Layer stagger snaps during dynamic UI cascade
for st, pan in ((2.82, -0.25), (2.94, 0.25), (3.06, -0.15), (3.22, 0.15)):
    place(mix, st, synth_keystroke(1.18), pan, 0.30)

# Final visual reveal logo lock at 4.05s
place(mix, 3.60, synth_riser(0.45), 0.0, 0.38)
place(mix, 4.05, synth_logo_hit(), 0.0, 0.90)

peak = float(np.max(np.abs(mix)))
if peak > 1e-6:
    mix = mix / peak * 0.88

raw_wav = ASSETS / "mix_raw_opening_5s.wav"
sf.write(str(raw_wav), mix.astype(np.float32), SR, subtype="PCM_24")

subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-2.0:LRA=9.0,alimiter=limit=0.76:level=false",
        "-ar", "48000", "-ac", "2", str(OUT_WAV),
    ],
    check=True,
)
print(f"OPENING_AUDIO_OK: {OUT_WAV} ({OUT_WAV.stat().st_size // 1024} KB)")
