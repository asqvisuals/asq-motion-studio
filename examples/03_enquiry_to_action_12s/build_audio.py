"""Original procedural audio + tactile UI SFX for 'From enquiry to action.' (12.0s, -14.0 LUFS).
Reuses src/asq_motion_studio/audio_engine.py directly!
"""
import sys
from pathlib import Path
import numpy as np
import soundfile as sf

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
from asq_motion_studio import audio_engine as ae

ASSETS = DEMO_DIR / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)
OUT_WAV = ASSETS / "master_audio_enquiry_12s.wav"

DUR = 12.0
SR = ae.SR
n = int(DUR * SR)
mix = np.zeros((n, 2), dtype=np.float64)

# Warm architectural chord bed (minimalist Dmaj7 -> Bm7 -> Gmaj7 -> A6)
mix = ae.mix_stereo(mix, ae.synth_chord_pad(3.0, (146.83, 185.0, 220.0, 277.18), gain=0.18), 0.0)
mix = ae.mix_stereo(mix, ae.synth_chord_pad(3.0, (123.47, 146.83, 185.0, 220.0), gain=0.20), 2.8)
mix = ae.mix_stereo(mix, ae.synth_chord_pad(3.2, (196.0, 246.94, 293.66, 369.99), gain=0.22), 5.6)
mix = ae.mix_stereo(mix, ae.synth_chord_pad(3.4, (146.83, 220.0, 277.18, 369.99), gain=0.25), 8.6)

# Subtle 100 BPM rhythmic pulse during active workflow (2.0 -> 8.8s)
pulse = ae.synth_percussion_pulse(6.6, bpm=100.0, gain=0.20)
mix = ae.mix_stereo(mix, pulse, 2.05)

# Exact frame-locked tactile transitions & confirms!
mix = ae.mix_stereo(mix, ae.synth_mechanical_click(seed=1, gain=0.38), 0.08, pan=0.0)    # Incoming enquiry lands
mix = ae.mix_stereo(mix, ae.synth_riser(0.55, 130.0, 440.0, gain=0.18), 1.65)           # Anticipation before morph
mix = ae.mix_stereo(mix, ae.synth_impact(0.65, gain=0.36, seed=2), 2.05)                # Shared-element morph begins
for idx, ft in enumerate((2.48, 2.74, 3.00, 3.26, 3.52)):
    mix = ae.mix_stereo(mix, ae.synth_mechanical_click(seed=10 + idx, gain=0.26), ft, pan=-0.2 + idx * 0.1)

# Workflow rail stage locks
for idx, wt in enumerate((5.35, 6.50, 7.65)):
    mix = ae.mix_stereo(mix, ae.synth_mechanical_click(seed=20 + idx, gain=0.34), wt, pan=0.0)
    mix = ae.mix_stereo(mix, ae.synth_chord_pad(0.45, (293.66 + idx * 45.0, 440.0 + idx * 55.0), gain=0.12), wt)

# Final resolution hit
mix = ae.mix_stereo(mix, ae.synth_impact(1.1, gain=0.52, seed=9), 9.00)

# Normalize safely and master to -14.0 LUFS with true peak guaranteed below -1.0 dBTP
import subprocess

peak = float(np.max(np.abs(mix)))
if peak > 1e-6:
    mix = mix / peak * 0.85

raw_wav = ASSETS / "mix_raw_enquiry_12s.wav"
sf.write(str(raw_wav), mix.astype(np.float32), SR, subtype="PCM_24")
subprocess.run(
    [
        "ffmpeg", "-y", "-v", "error", "-i", str(raw_wav),
        "-af", "loudnorm=I=-14.0:TP=-2.8:LRA=10.0,alimiter=limit=0.68:level=false",
        "-ar", str(SR), "-ac", "2", str(OUT_WAV),
    ],
    check=True,
)
print(f"AUDIO_OK: {OUT_WAV} ({OUT_WAV.stat().st_size // 1024} KB)")
