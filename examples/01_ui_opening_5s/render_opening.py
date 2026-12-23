"""5-SECOND FLAGSHIP OPENING — Unofficial ChatGPT SaaS Commercial.
1080x1920, 30 fps, 150 frames, H.264 + AAC 48 kHz stereo.

Linear / Stripe / Vercel motion language:
  - Oversized monolithic blinking cursor -> seamless spring morph -> detailed composer
  - Frame-locked tactile typing: "What if?" (exact transient sync with audio!)
  - Asymmetric shared-element expansion into a bold, layered full-width dark-glass workspace
  - Powerful convergence reveal with light sweep across the 6-petal rosette logo
"""
import math
import subprocess
import sys
from pathlib import Path
import numpy as np
import skia
import uharfbuzz as hb

PROJ = Path(__file__).resolve().parent
ASSETS = PROJ / "assets"
PREV_DIR = PROJ / "previews"
OUT_DIR = PROJ / "output"
PREV_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

AUDIO_PATH = ASSETS / "master_audio_opening_5s.wav"
OUT_MP4 = OUT_DIR / "ChatGPT-Opening-5s.mp4"

W, H, FPS = 1080, 1920, 30
DUR = 5.0
NFRAMES = 150

sys.path.insert(0, str(PROJ.parents[1] / "src"))
from asq_motion_studio.motion_helpers import resolve_font
FONT_BOLD = resolve_font("ASQ_FONT_BOLD", ("segoeuib.ttf", "arialbd.ttf"))
FONT_REG = resolve_font("ASQ_FONT_REG", ("segoeui.ttf", "arial.ttf"))
FONT_MONO = resolve_font("ASQ_FONT_MONO", ("consolab.ttf", "consola.ttf"))

with open(FONT_BOLD, "rb") as _f:
    _face = hb.Face(_f.read())
_hbf = hb.Font(_face)
_hbf.scale = (64, 64)
_buf = hb.Buffer()
_buf.add_str("What if?")
_buf.guess_segment_properties()
hb.shape(_hbf, _buf)
print(f"HarfBuzz verified hero prompt -> {len(_buf.glyph_infos)} glyphs")

TF_BOLD = skia.Typeface.MakeFromFile(FONT_BOLD)
TF_REG = skia.Typeface.MakeFromFile(FONT_REG)
TF_MONO = skia.Typeface.MakeFromFile(FONT_MONO)

# Obsidian & warm ivory luxury palette
BG = (7, 7, 9)
SURF = (18, 19, 22)
SURF_HI = (28, 29, 34)
IVORY = (246, 243, 236)
IVORY_DIM = (176, 173, 166)
STONE = (106, 104, 100)

# Exact frame-locked keystroke times matching build_opening_audio.py!
PROMPT = "What if?"
KEY_TIMES = [1.28, 1.40, 1.51, 1.62, 1.76, 1.88, 1.99, 2.13]


def spring(u, zeta=0.78, omega=12.5):
    u = max(0.0, min(1.0, u))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    wd = omega * math.sqrt(max(1e-6, 1.0 - zeta * zeta))
    env = math.exp(-zeta * omega * u)
    return 1.0 - env * (math.cos(wd * u) + (zeta / math.sqrt(max(1e-6, 1.0 - zeta * zeta))) * math.sin(wd * u))


def expo_out(u):
    u = max(0.0, min(1.0, u))
    return 1.0 if u == 1.0 else 1.0 - 2.0 ** (-10.0 * u)


def smoothstep(x, a, b):
    u = max(0.0, min(1.0, (x - a) / max(1e-6, b - a)))
    return u * u * (3.0 - 2.0 * u)


def lerp(a, b, u):
    return a + (b - a) * u


def draw_studio_bg(c, t):
    # Subtle architectural radial light falloff following the focal action
    cx = W * 0.5
    cy = H * (0.49 - 0.04 * smoothstep(t, 3.8, 4.4))
    g = skia.GradientShader.MakeRadial(
        center=(cx, cy), radius=H * 0.62,
        colors=[skia.Color(30, 31, 36), skia.Color(12, 12, 15), skia.Color(*BG)],
    )
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))

    # Very subtle Linear/Vercel-style dark-mode hairline grid
    gp = skia.Paint(Color=skia.Color(246, 243, 236, 9), StrokeWidth=1.0)
    for x in range(135, W, 135):
        c.drawLine(x, 0, x, H, gp)
    for y in range(160, H, 160):
        c.drawLine(0, y, W, y, gp)


def draw_rosette_logo(c, cx, cy, size, draw_frac=1.0, alpha=1.0):
    a = int(255 * max(0.0, min(1.0, alpha)))
    if a <= 2:
        return
    p = skia.Paint(
        Color=skia.Color(*IVORY, a),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=size * 0.085,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
        AntiAlias=True,
    )
    r_orb = size * 0.255
    r_petal = size * 0.295
    for k in range(6):
        ang_deg = k * 60.0 + (1.0 - draw_frac) * 32.0
        ang = math.radians(ang_deg)
        c.save()
        c.translate(cx + math.cos(ang) * r_orb * draw_frac, cy + math.sin(ang) * r_orb * draw_frac)
        c.rotate(ang_deg + 30.0)
        rect = skia.RRect.MakeRectXY(
            skia.Rect.MakeXYWH(-r_petal * 0.88, -r_petal * 0.62, r_petal * 1.76, r_petal * 1.24),
            r_petal * 0.62, r_petal * 0.62,
        )
        c.drawRRect(rect, p)
        c.restore()


def draw_composer_bar(c, rect, radius, t, alpha=1.0):
    a = int(255 * alpha)
    rrect = skia.RRect.MakeRectXY(rect, radius, radius)
    # Soft studio elevation shadow
    c.drawRRect(
        skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rect.left(), rect.top() + 26, rect.width(), rect.height()), radius, radius),
        skia.Paint(Color=skia.Color(0, 0, 0, int(155 * alpha)), AntiAlias=True),
    )
    # Surface gradient with subtle top specular bevel (Stripe/Linear depth!)
    sg = skia.GradientShader.MakeLinear(
        points=[(0, rect.top()), (0, rect.bottom())],
        colors=[skia.Color(28, 29, 34, a), skia.Color(17, 18, 21, a)],
    )
    c.drawRRect(rrect, skia.Paint(Shader=sg, AntiAlias=True))
    c.drawRRect(rrect, skia.Paint(Color=skia.Color(*IVORY, int(52 * alpha)), Style=skia.Paint.kStroke_Style, StrokeWidth=1.8, AntiAlias=True))
    # Top lip highlight
    c.drawLine(
        rect.left() + radius * 0.7, rect.top() + 2,
        rect.right() - radius * 0.7, rect.top() + 2,
        skia.Paint(Color=skia.Color(*IVORY, int(90 * alpha)), StrokeWidth=1.5, AntiAlias=True),
    )


def draw_layered_workspace(c, t, rect, alpha):
    """Dynamic unified dark-glass interface — NO generic floating cards!"""
    if alpha <= 0.02:
        return
    a = int(255 * alpha)
    x0, y0, w, h = rect.left(), rect.top(), rect.width(), rect.height()
    # Left sidebar rail
    rail_w = 185.0
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, rail_w, h), skia.Paint(Color=skia.Color(13, 14, 17, int(245 * alpha))))
    c.drawLine(x0 + rail_w, y0, x0 + rail_w, y0 + h, skia.Paint(Color=skia.Color(*IVORY, int(28 * alpha)), StrokeWidth=1.2))

    # Mini rosette mark in rail
    draw_rosette_logo(c, x0 + 52, y0 + 54, 40, draw_frac=1.0, alpha=alpha * 0.9)
    c.drawString("NEW", x0 + 88, y0 + 61, skia.Font(TF_MONO, 18), skia.Paint(Color=skia.Color(*IVORY, int(190 * alpha)), AntiAlias=True))

    # Sidebar history rows (staggered 35ms)
    for idx, label in enumerate(("Launch plan", "API schema", "Motion spec", "Draft v2")):
        ru = expo_out((t - (2.78 + idx * 0.055)) / 0.32)
        ra = int(255 * ru * alpha)
        if ra > 2:
            c.drawRRect(
                skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x0 + 20, y0 + 126 + idx * 58, rail_w - 40, 42), 10, 10),
                skia.Paint(Color=skia.Color(*IVORY, int((28 if idx == 0 else 10) * ru * alpha)), AntiAlias=True),
            )
            c.drawString(label, x0 + 34, y0 + 153 + idx * 58, skia.Font(TF_REG, 19),
                         skia.Paint(Color=skia.Color(*(IVORY if idx == 0 else IVORY_DIM), ra), AntiAlias=True))

    # Main content column
    mx = x0 + rail_w + 46
    mw = w - rail_w - 92
    # Prompt echo chip at top right
    cu = expo_out((t - 2.66) / 0.32)
    c.drawRRect(
        skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx + mw - 235, y0 + 42, 235, 58), 29, 29),
        skia.Paint(Color=skia.Color(*SURF_HI, int(255 * cu * alpha)), AntiAlias=True),
    )
    c.drawString("What if?", mx + mw - 182, y0 + 81, skia.Font(TF_BOLD, 30),
                 skia.Paint(Color=skia.Color(*IVORY, int(255 * cu * alpha)), AntiAlias=True))

    # Hero generated answer headline
    hu = expo_out((t - 2.82) / 0.38)
    c.drawString("Build the", mx, y0 + 190 + (1.0 - hu) * 16, skia.Font(TF_BOLD, 56),
                 skia.Paint(Color=skia.Color(*IVORY, int(255 * hu * alpha)), AntiAlias=True))
    c.drawString("impossible.", mx, y0 + 256 + (1.0 - hu) * 16, skia.Font(TF_BOLD, 56),
                 skia.Paint(Color=skia.Color(*IVORY_DIM, int(255 * hu * alpha)), AntiAlias=True))

    # Structured unified pane: Code + live velocity bars locked inside one cohesive grid!
    pu = spring((t - 2.94) / 0.55, zeta=0.78, omega=12.0)
    py = y0 + 320 + (1.0 - pu) * 28
    ph = 310.0
    pane = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(mx, py, mw, ph), 22, 22)
    c.drawRRect(pane, skia.Paint(Color=skia.Color(12, 13, 16, int(235 * alpha)), AntiAlias=True))
    c.drawRRect(pane, skia.Paint(Color=skia.Color(*IVORY, int(34 * alpha)), Style=skia.Paint.kStroke_Style, StrokeWidth=1.4, AntiAlias=True))
    c.drawString("engine.ts", mx + 28, py + 42, skia.Font(TF_MONO, 20), skia.Paint(Color=skia.Color(*STONE, int(220 * alpha)), AntiAlias=True))
    c.drawLine(mx, py + 60, mx + mw, py + 60, skia.Paint(Color=skia.Color(*IVORY, int(20 * alpha)), StrokeWidth=1.2))
    for i, ln in enumerate(("const idea = capture('What if?');", "const flow = spring(idea, { z: 0.8 });", "export default launch(flow);")):
        lu = expo_out((t - (3.02 + i * 0.065)) / 0.34)
        c.drawString(ln, mx + 28, py + 114 + i * 54, skia.Font(TF_MONO, 23),
                     skia.Paint(Color=skia.Color(*(IVORY if i == 2 else IVORY_DIM), int(255 * lu * alpha)), AntiAlias=True))

    # Bottom unified mini bar strip (chart telemetry snapping in smoothly!)
    by = py + ph + 36
    bu_vals = [0.32, 0.54, 0.48, 0.76, 0.92]
    bw_i = (mw - 4 * 20) / 5.0
    for i, val in enumerate(bu_vals):
        vu = spring((t - (3.12 + i * 0.05)) / 0.50, zeta=0.72, omega=12.5)
        bh = 138.0 * val * vu
        bx = mx + i * (bw_i + 20)
        col = IVORY if i == 4 else (92, 92, 98)
        c.drawRRect(
            skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(bx, by + 138.0 - bh, bw_i, max(6.0, bh)), 10, 10),
            skia.Paint(Color=skia.Color(*col, int(240 * alpha)), AntiAlias=True),
        )


def main():
    ffmpeg_log = OUT_DIR / "ffmpeg_opening.log"
    log_f = open(ffmpeg_log, "w", encoding="utf-8")
    cmd = [
        "ffmpeg", "-y",
        "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
        "-i", str(AUDIO_PATH),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "fast", "-crf", "17", "-pix_fmt", "yuv420p",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
        "-shortest", "-movflags", "+faststart",
        str(OUT_MP4),
    ]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=log_f)

    previews = {12, 48, 72, 96, 128}

    for i in range(NFRAMES):
        t = i / float(FPS)
        surf = skia.Surface(W, H)
        c = surf.getCanvas()
        draw_studio_bg(c, t)

        if t < 0.82:
            # Beat 1: Oversized monolithic blinking cursor!
            blink = 1.0 if (math.sin(t * 11.5) > -0.25 or t > 0.65) else 0.14
            pulse_s = 0.96 + 0.04 * spring(t / 0.45, zeta=0.72, omega=10.0)
            cw, ch = 30.0 * pulse_s, 290.0 * pulse_s
            rect = skia.RRect.MakeRectXY(
                skia.Rect.MakeXYWH((W - cw) * 0.5, (H - ch) * 0.5, cw, ch), 15.0, 15.0
            )
            # Soft vertical glow halo
            c.drawRRect(
                skia.RRect.MakeRectXY(skia.Rect.MakeXYWH((W - cw) * 0.5 - 12, (H - ch) * 0.5 - 12, cw + 24, ch + 24), 26, 26),
                skia.Paint(Color=skia.Color(*IVORY, int(35 * blink)), AntiAlias=True),
            )
            c.drawRRect(rect, skia.Paint(Color=skia.Color(*IVORY, int(255 * blink)), AntiAlias=True))

        elif t < 2.52:
            # Beat 2: Cursor snaps into bold full-width ChatGPT composer & types "What if?"
            mu = spring((t - 0.82) / 0.48, zeta=0.76, omega=12.5)
            cw = lerp(30.0, 940.0, mu)
            ch = lerp(290.0, 210.0, mu)
            cr = lerp(15.0, 62.0, mu)
            rect = skia.Rect.MakeXYWH((W - cw) * 0.5, (H - ch) * 0.5, cw, ch)
            draw_composer_bar(c, rect, cr, t, alpha=1.0)

            # Frame-locked typed text inside masked clip
            rrect = skia.RRect.MakeRectXY(rect, cr, cr)
            c.save()
            c.clipRRect(rrect, doAntiAlias=True)
            nchars = sum(1 for kt in KEY_TIMES if t >= kt)
            shown = PROMPT[:nchars]
            f_pr = skia.Font(TF_BOLD, 74)
            tx = rect.left() + 64
            ty = rect.centerY() + 26
            c.drawString(shown, tx, ty, f_pr, skia.Paint(Color=skia.Color(*IVORY, 255), AntiAlias=True))

            # Active blinking cursor beside text
            cur_x = tx + f_pr.measureText(shown) + 10
            cur_on = (t < 2.25) or (math.sin(t * 14.0) > 0.0)
            if cur_on and mu > 0.5:
                c.drawRRect(
                    skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(cur_x, ty - 66, 7.0, 82.0), 3.5, 3.5),
                    skia.Paint(Color=skia.Color(*IVORY, 255), AntiAlias=True),
                )

            # Tactile ivory send button on right (depresses at 2.48s!)
            press = 1.0 - 0.16 * math.sin(max(0.0, min(1.0, (t - 2.44) / 0.16)) * math.pi)
            bx, by, br = rect.right() - 88, rect.centerY(), 48.0 * press
            ba = int(255 if nchars > 0 else 80)
            c.drawCircle(bx, by, br, skia.Paint(Color=skia.Color(*IVORY, ba), AntiAlias=True))
            ap = skia.Paint(Color=skia.Color(*BG, 255), Style=skia.Paint.kStroke_Style, StrokeWidth=5.0, StrokeCap=skia.Paint.kRound_Cap, AntiAlias=True)
            c.drawLine(bx, by + 15 * press, bx, by - 15 * press, ap)
            c.drawLine(bx - 12 * press, by - 3 * press, bx, by - 15 * press, ap)
            c.drawLine(bx + 12 * press, by - 3 * press, bx, by - 15 * press, ap)
            c.restore()

        elif t < 4.02:
            # Beat 3: Shared-element container expansion into layered full-width dark-glass workspace!
            eu = spring((t - 2.52) / 0.55, zeta=0.76, omega=11.5)
            cw = lerp(940.0, 996.0, eu)
            ch = lerp(210.0, 980.0, eu)
            cr = lerp(62.0, 36.0, eu)
            # Subtle collapse start right before reveal at 3.82s
            cu = smoothstep(t, 3.80, 4.02)
            cw = lerp(cw, 230.0, cu)
            ch = lerp(ch, 230.0, cu)
            cr = lerp(cr, 115.0, cu)
            rect = skia.Rect.MakeXYWH((W - cw) * 0.5, (H - ch) * 0.5, cw, ch)
            draw_composer_bar(c, rect, cr, t, alpha=1.0 - cu * 0.15)
            c.save()
            c.clipRRect(skia.RRect.MakeRectXY(rect, cr, cr), doAntiAlias=True)
            draw_layered_workspace(c, t, rect, alpha=(1.0 - cu) * smoothstep(t, 2.54, 2.75))
            c.restore()

        else:
            # Beat 4: Powerful visual reveal — interlocking rosette logo + crisp light sweep!
            ru = spring((t - 4.02) / 0.65, zeta=0.72, omega=10.5)
            la = smoothstep(t, 4.02, 4.22)
            draw_rosette_logo(c, W * 0.5, H * 0.44, 240.0, draw_frac=min(1.0, ru), alpha=la)

            # Title lockup underneath
            tu = expo_out((t - 4.18) / 0.48)
            ta = int(255 * tu)
            f_t1 = skia.Font(TF_BOLD, 54)
            t1 = "FROM THOUGHT"
            t2 = "TO POSSIBILITY."
            c.drawString(t1, (W - f_t1.measureText(t1)) * 0.5, H * 0.59 + (1.0 - tu) * 18.0, f_t1,
                         skia.Paint(Color=skia.Color(*IVORY, ta), AntiAlias=True))
            c.drawString(t2, (W - f_t1.measureText(t2)) * 0.5, H * 0.632 + (1.0 - tu) * 18.0, f_t1,
                         skia.Paint(Color=skia.Color(*IVORY_DIM, ta), AntiAlias=True))

        # Subtle honest attribution footer
        fa = int(170 * smoothstep(t, 0.3, 1.0))
        ftxt = "UNOFFICIAL CONCEPT"
        ff = skia.Font(TF_MONO, 18)
        c.drawString(ftxt, (W - ff.measureText(ftxt)) * 0.5, H - 104, ff,
                     skia.Paint(Color=skia.Color(*STONE, fa), AntiAlias=True))

        img = surf.makeImageSnapshot()
        arr = np.asarray(img.toarray(colorType=skia.kRGBA_8888_ColorType), dtype=np.uint8)[:, :, :3].copy()
        if i in previews:
            skia.Image.fromarray(
                np.dstack([arr, np.full((H, W, 1), 255, dtype=np.uint8)]),
                colorType=skia.kRGBA_8888_ColorType,
            ).save(str(PREV_DIR / f"open_{i:04d}.png"), skia.kPNG)
        proc.stdin.write(arr.tobytes())

    proc.stdin.close()
    ret = proc.wait()
    log_f.close()
    if ret != 0:
        print("FFMPEG ERROR:", ffmpeg_log.read_text(encoding="utf-8", errors="ignore")[-1000:])
        sys.exit(ret)

    mb = OUT_MP4.stat().st_size / (1024 * 1024)
    print(f"OPENING_RENDER_OK: {OUT_MP4} ({mb:.2f} MB, {NFRAMES} frames, {W}x{H} @ {FPS}fps)")


if __name__ == "__main__":
    main()
