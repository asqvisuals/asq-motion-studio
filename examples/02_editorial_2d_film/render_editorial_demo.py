"""Minimal 2D editorial paper-cut motion graphics example (no personal paths, no branding).
Run: python examples/02_editorial_2d_film/render_editorial_demo.py
"""
import subprocess
import sys
from pathlib import Path
import numpy as np
import skia

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from asq_motion_studio import motion_helpers as mh

W, H, FPS, NFRAMES = 1080, 1920, 30, 120  # 4.0 seconds
OUT_DIR = Path(__file__).resolve().parent / "output"
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_MP4 = OUT_DIR / "editorial_2d_demo.mp4"

TF_SERIF, _ = mh.load_typeface("ASQ_FONT_SERIF", ("georgiab.ttf", "segoeuib.ttf", "arialbd.ttf"))
TF_MONO, _ = mh.load_typeface("ASQ_FONT_MONO", ("consolab.ttf", "consola.ttf", "arial.ttf"))
GRAIN = mh.make_paper_grain(H, W, strength=6, seed=42)

BLACK = (11, 11, 13)
IVORY = (244, 238, 226)
GOLD = (200, 161, 86)


def main():
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
        "-movflags", "+faststart", str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(NFRAMES):
        t = i / float(FPS)
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(*BLACK, 255)))

        # Diagonal ivory paper peel revealing dark gold editorial headline
        peel = mh.smoothstep(t, 0.35, 1.55)
        f_lg = skia.Font(TF_SERIF, 92)
        u_txt = mh.expo_out((t - 0.65) / 0.55)
        c.drawString("CLARITY", 84, 860 + (1 - u_txt) * 28, f_lg, skia.Paint(Color=skia.Color(*IVORY, int(255 * u_txt)), AntiAlias=True))
        c.drawString("BY DESIGN.", 84, 968 + (1 - u_txt) * 28, f_lg, skia.Paint(Color=skia.Color(*GOLD, int(255 * u_txt)), AntiAlias=True))

        # Expanding gold bar
        bu = mh.spring((t - 1.0) / 0.65, zeta=0.72, omega=11.0)
        c.drawRect(skia.Rect.MakeXYWH(84, 1020, 420 * bu, 6), skia.Paint(Color=skia.Color(*GOLD, 255)))

        if peel < 0.99:
            y_off = -peel * (H + 220)
            clip = skia.Path()
            clip.moveTo(0, 0)
            clip.lineTo(W, 0)
            clip.lineTo(W, 1820 + y_off)
            clip.lineTo(0, 2060 + y_off)
            clip.close()
            c.save()
            c.clipPath(clip, doAntiAlias=True)
            c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Color=skia.Color(*IVORY, 255)))
            c.restore()
            c.drawLine(0, 2060 + y_off, W, 1820 + y_off, skia.Paint(Color=skia.Color(*GOLD, 255), StrokeWidth=6))

        frame = mh.apply_grain(mh.surface_to_rgb(surf), GRAIN)
        proc.stdin.write(frame.tobytes())

    proc.stdin.close()
    if proc.wait() != 0:
        raise RuntimeError("FFmpeg encoding failed")
    print(f"OK: {OUT_MP4}")


if __name__ == "__main__":
    main()
