"""Flagship 12-second ASQ Motion Studio Demo: 'From enquiry to action.'
Supports --proof to render ONLY the hardest 3.0s transition (t=2.0s..5.0s, 90 frames)
for visual inspection before committing to the full 12.0s render.

Uses toolkit's native 2D modules:
  - src/asq_motion_studio/motion_helpers.py (springs, expo_out, smoothstep, fonts, grain)
  - Skia antialiased vector rendering, clip masks, moving drafting-grid background
  - Unbranded by default; zero fake metrics, zero third-party logos, zero chapter numbers.
"""
import argparse
import math
import subprocess
import sys
from pathlib import Path
import numpy as np
import skia

DEMO_DIR = Path(__file__).resolve().parent
REPO_ROOT = DEMO_DIR.parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))
from asq_motion_studio import motion_helpers as mh

ASSETS = DEMO_DIR / "assets"
OUT_DIR = DEMO_DIR / "output"
PREV_DIR = DEMO_DIR / "previews"
for d in (ASSETS, OUT_DIR, PREV_DIR):
    d.mkdir(parents=True, exist_ok=True)

W, H, FPS = 1080, 1920, 30
DUR = 12.0
NFRAMES = int(DUR * FPS)  # 360

TF_BOLD, _ = mh.load_typeface("ASQ_FONT_BOLD", ("segoeuib.ttf", "arialbd.ttf"))
TF_REG, _ = mh.load_typeface("ASQ_FONT_REG", ("segoeui.ttf", "arial.ttf"))
TF_MONO, _ = mh.load_typeface("ASQ_FONT_MONO", ("consolab.ttf", "consola.ttf"))
TF_SERIF, _ = mh.load_typeface("ASQ_FONT_SERIF", ("georgiab.ttf", "segoeuib.ttf"))

GRAIN = mh.make_paper_grain(H, W, strength=5, seed=2026)

# Fresh architectural studio palette (NOT generic black+neon or SaaS blue!)
BG_DEEP = (13, 17, 20)
BG_MID = (20, 27, 32)
IVORY = (244, 240, 231)
PAPER = (234, 228, 214)
INK = (19, 23, 27)
INK_MUTED = (96, 102, 106)
COPPER = (200, 138, 75)
COPPER_HI = (232, 182, 124)
SAGE = (59, 140, 122)
SAGE_HI = (108, 188, 168)


def draw_moving_bg(c, t):
    """Living drafting-table background that drifts smoothly with the composition."""
    # Moving soft diagonal studio light sweep
    lx = W * (0.28 + 0.44 * (0.5 + 0.5 * math.sin(t * 0.42)))
    ly = H * (0.36 + 0.14 * math.cos(t * 0.35))
    g = skia.GradientShader.MakeRadial(
        center=(lx, ly), radius=H * 0.68,
        colors=[skia.Color(34, 44, 52), skia.Color(*BG_MID), skia.Color(*BG_DEEP)],
    )
    c.drawRect(skia.Rect.MakeWH(W, H), skia.Paint(Shader=g))

    # Parallax drafting grid drifting gently up-left with motion momentum
    drift_x = -(t * 18.0) % 120.0
    drift_y = -(t * 28.0) % 120.0
    gp = skia.Paint(Color=skia.Color(*IVORY, 12), StrokeWidth=1.0)
    for x in np.arange(drift_x - 120, W + 120, 120):
        c.drawLine(float(x), 0, float(x), H, gp)
    for y in np.arange(drift_y - 120, H + 120, 120):
        c.drawLine(0, float(y), W, float(y), gp)

    # Diagonal subtle copper datum rule gliding across lower field
    ry = H * 0.78 - t * 24.0
    c.drawLine(-40, ry, W + 40, ry - 220, skia.Paint(Color=skia.Color(*COPPER, 26), StrokeWidth=1.5))


def draw_soft_shadow(c, rect, radius, y_off=26, alpha=130):
    sr = skia.RRect.MakeRectXY(
        skia.Rect.MakeXYWH(rect.left() + 6, rect.top() + y_off, rect.width(), rect.height()),
        radius, radius,
    )
    c.drawRRect(sr, skia.Paint(Color=skia.Color(0, 0, 0, alpha), AntiAlias=True))


def draw_check_mark(c, cx, cy, size, col_rgb, alpha=1.0, stroke=4.0):
    alpha = max(0.0, min(1.0, alpha))
    if alpha <= 0.01:
        return
    p = skia.Paint(
        Color=skia.Color(*col_rgb, int(255 * alpha)),
        Style=skia.Paint.kStroke_Style,
        StrokeWidth=stroke,
        StrokeCap=skia.Paint.kRound_Cap,
        StrokeJoin=skia.Paint.kRound_Join,
        AntiAlias=True,
    )
    c.drawLine(cx - size * 0.48, cy + size * 0.04, cx - size * 0.12, cy + size * 0.40, p)
    c.drawLine(cx - size * 0.12, cy + size * 0.40, cx + size * 0.52, cy - size * 0.36, p)


def draw_frame(c, t):
    draw_moving_bg(c, t)

    # ---------------- SCENE 1 & 2 SHARED-ELEMENT SHEET (0.0 -> 5.0s) ----------------
    if t < 5.0:
        # Incoming snap (0.0..0.48s) -> brief live hold -> continuous morph (2.0..3.65s) into Client Record!
        in_u = mh.spring(t / 0.58, zeta=0.72, omega=11.0)
        morph_u = mh.spring((t - 2.05) / 1.15, zeta=0.76, omega=8.8)

        # Shared-element container geometry: compact enquiry slip -> tall structured client ledger!
        cw = mh.lerp(880.0, 924.0, morph_u)
        ch = mh.lerp(420.0, 980.0, morph_u)
        cx = W * 0.5
        cy = mh.lerp(H * 0.52 + (1.0 - in_u) * 140.0, H * 0.49, morph_u)
        cr = mh.lerp(28.0, 22.0, morph_u)

        # Slight tactile micro-tilt settling flat during morph
        tilt = mh.lerp(-2.2, 0.0, morph_u) * in_u
        rect = skia.Rect.MakeXYWH(-cw * 0.5, -ch * 0.5, cw, ch)
        rrect = skia.RRect.MakeRectXY(rect, cr, cr)

        # Layered depth folio peeking behind the main sheet (emerges during morph!)
        if morph_u > 0.02:
            c.save()
            c.translate(cx + 18 * morph_u, cy + 20 * morph_u)
            c.rotate(1.6 * morph_u)
            back_r = skia.RRect.MakeRectXY(rect, cr, cr)
            c.drawRRect(back_r, skia.Paint(Color=skia.Color(*COPPER, int(235 * min(1.0, morph_u * 1.4))), AntiAlias=True))
            c.restore()

        c.save()
        c.translate(cx, cy)
        c.rotate(tilt)
        draw_soft_shadow(c, rect, cr, y_off=32, alpha=145)
        c.drawRRect(rrect, skia.Paint(Color=skia.Color(*IVORY, 255), AntiAlias=True))
        c.drawRRect(rrect, skia.Paint(Color=skia.Color(*INK, 28), Style=skia.Paint.kStroke_Style, StrokeWidth=1.5, AntiAlias=True))

        # Clip contents cleanly inside persistent morphing sheet
        c.save()
        c.clipRRect(rrect, doAntiAlias=True)

        # Shared accent top bar (expands softly from copper -> sage as record locks!)
        bar_col = tuple(int(mh.lerp(COPPER[k], SAGE[k], mh.smoothstep(t, 3.1, 3.9))) for k in range(3))
        c.drawRect(skia.Rect.MakeXYWH(rect.left(), rect.top(), cw, 12.0), skia.Paint(Color=skia.Color(*bar_col, 255)))

        # Persistent sender badge (shared element traveling smoothly upward to record header!)
        hx = rect.left() + 58
        hy = rect.top() + mh.lerp(88.0, 96.0, morph_u)
        c.drawCircle(hx + 28, hy, 28, skia.Paint(Color=skia.Color(*INK, 255), AntiAlias=True))
        fh = skia.Font(TF_SERIF, 30)
        c.drawString("H", hx + 28 - fh.measureText("H") * 0.5, hy + 10.5, fh, skia.Paint(Color=skia.Color(*IVORY, 255), AntiAlias=True))

        # Shared title text smoothly stays anchored!
        c.drawString("Hana Sato", hx + 76, hy - 2, skia.Font(TF_BOLD, 34), skia.Paint(Color=skia.Color(*INK, 255), AntiAlias=True))
        sub_alpha = int(255 * (1.0 - mh.smoothstep(t, 2.0, 2.45)))
        rec_alpha = int(255 * mh.smoothstep(t, 2.45, 3.05))
        if sub_alpha > 2:
            c.drawString("NEW ENQUIRY  ·  STUDIO INBOX", hx + 76, hy + 28, skia.Font(TF_MONO, 19),
                         skia.Paint(Color=skia.Color(*COPPER, sub_alpha), AntiAlias=True))
        if rec_alpha > 2:
            c.drawString("CLIENT RECORD  ·  STRUCTURED", hx + 76, hy + 28, skia.Font(TF_MONO, 19),
                         skia.Paint(Color=skia.Color(*SAGE, rec_alpha), AntiAlias=True))

        # Incoming message quote (slides up & transforms into brief summary!)
        msg_y = rect.top() + mh.lerp(205.0, 200.0, morph_u)
        c.drawString("“Looking to redesign our", hx, msg_y, skia.Font(TF_SERIF, 40),
                     skia.Paint(Color=skia.Color(*INK, 255), AntiAlias=True))
        c.drawString("brand launch site next quarter.”", hx, msg_y + 54, skia.Font(TF_SERIF, 40),
                     skia.Paint(Color=skia.Color(*INK, 255), AntiAlias=True))

        # Incoming pulse dot (0..2s) morphs into 'Captured' check badge
        if t < 2.35:
            pa = 1.0 - mh.smoothstep(t, 1.95, 2.35)
            pulse = 0.55 + 0.45 * math.sin(t * 10.0)
            c.drawCircle(rect.right() - 78, hy, 12 + 8 * pulse, skia.Paint(Color=skia.Color(*COPPER, int(75 * pa)), AntiAlias=True))
            c.drawCircle(rect.right() - 78, hy, 8, skia.Paint(Color=skia.Color(*COPPER, int(255 * pa)), AntiAlias=True))
        else:
            ca = mh.expo_out((t - 2.35) / 0.35)
            c.drawCircle(rect.right() - 78, hy, 22 * ca, skia.Paint(Color=skia.Color(*SAGE, int(255 * ca)), AntiAlias=True))
            draw_check_mark(c, rect.right() - 78, hy, 18 * ca, IVORY, ca, 3.2)

        # Structured Client Record fields peeling open sequentially (staggered masked rows!)
        fields = [
            ("SCOPE", "Brand Launch Website", 2.48),
            ("TIMELINE", "Next Quarter Kickoff", 2.74),
            ("SOURCE", "Direct Studio Enquiry", 3.00),
            ("OWNER", "Assigned · Lead Producer", 3.26),
            ("NEXT STEP", "Reply & Schedule Discovery", 3.52),
        ]
        for idx, (k_lbl, val, t_start) in enumerate(fields):
            fu = mh.expo_out((t - t_start) / 0.45)
            if fu <= 0.01:
                continue
            fy = rect.top() + 345 + idx * 116
            c.drawLine(hx, fy - 24, rect.right() - 58, fy - 24,
                       skia.Paint(Color=skia.Color(*INK, int(34 * fu)), StrokeWidth=1.4))
            c.drawString(k_lbl, hx, fy + 16 + (1 - fu) * 14, skia.Font(TF_MONO, 20),
                         skia.Paint(Color=skia.Color(*INK_MUTED, int(255 * fu)), AntiAlias=True))
            c.drawString(val, hx, fy + 58 + (1 - fu) * 16, skia.Font(TF_BOLD, 34),
                         skia.Paint(Color=skia.Color(*INK, int(255 * fu)), AntiAlias=True))
            # Subtle sage lock dot right edge on last settled rows
            if idx == len(fields) - 1:
                c.drawRRect(
                    skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(rect.right() - 186, fy + 16, 128 * fu, 40), 20, 20),
                    skia.Paint(Color=skia.Color(*SAGE, int(255 * fu)), AntiAlias=True),
                )
                c.drawString("QUEUED", rect.right() - 152, fy + 43, skia.Font(TF_MONO, 19),
                             skia.Paint(Color=skia.Color(*IVORY, int(255 * fu)), AntiAlias=True))

        c.restore()
        c.restore()

        # Strong hook headline above card (0..2.1s -> transforms to subtle caption label)
        if t < 2.25:
            hu = mh.expo_out(t / 0.36) * (1.0 - mh.smoothstep(t, 1.9, 2.25))
            c.drawString("One enquiry.", 88, 390 + (1 - hu) * 24, skia.Font(TF_SERIF, 82),
                         skia.Paint(Color=skia.Color(*IVORY, int(255 * hu)), AntiAlias=True))
        else:
            lu = mh.expo_out((t - 2.30) / 0.40) * (1.0 - mh.smoothstep(t, 4.7, 5.0))
            c.drawString("Captured. Structured.", 84, 305 + (1 - lu) * 18, skia.Font(TF_SERIF, 62),
                         skia.Paint(Color=skia.Color(*IVORY, int(255 * lu)), AntiAlias=True))

    # ---------------- SCENE 3: WORKFLOW CONVEYOR (5.0 -> 9.0s) ----------------
    elif t < 9.0:
        u = (t - 5.0) / 4.0
        # Fresh visual language: crisp horizontal architectural rail / track with traveling token!
        in_u = mh.expo_out((t - 5.0) / 0.45)
        out_u = 1.0 - mh.smoothstep(t, 8.65, 9.0)
        alpha = in_u * out_u

        c.drawString("Moving with intent.", 84, 320 + (1 - in_u) * 18, skia.Font(TF_SERIF, 64),
                     skia.Paint(Color=skia.Color(*IVORY, int(255 * alpha)), AntiAlias=True))

        # Three clean stepped workflow stations connected by one continuous copper-to-sage spine!
        sx = 165.0
        ys = [640.0, 990.0, 1340.0]
        stages = [
            ("ENQUIRY RECEIVED", "Hana Sato · Launch site", 5.00),
            ("FOLLOW-UP SENT", "Discovery brief & times", 6.15),
            ("TASK SCHEDULED", "Kickoff added to sprint", 7.30),
        ]
        # Spine track
        c.drawLine(sx, ys[0], sx, ys[2], skia.Paint(Color=skia.Color(*IVORY, int(45 * alpha)), StrokeWidth=4.0))
        # Animated filled spine progress traveling smoothly with momentum!
        prog = mh.smoothstep(t, 5.15, 7.85)
        y_head = mh.lerp(ys[0], ys[2], prog)
        c.drawLine(sx, ys[0], sx, y_head, skia.Paint(Color=skia.Color(*SAGE_HI, int(245 * alpha)), StrokeWidth=5.0))
        # Glowing moving shuttle marker
        c.drawCircle(sx, y_head, 26, skia.Paint(Color=skia.Color(*SAGE, int(85 * alpha)), AntiAlias=True))
        c.drawCircle(sx, y_head, 12, skia.Paint(Color=skia.Color(*IVORY, int(255 * alpha)), AntiAlias=True))

        # Crisp paper-strip banners (NOT generic rounded SaaS dashboard boxes!)
        for idx, (st_title, st_sub, t_hit) in enumerate(stages):
            sy = ys[idx]
            active = mh.spring((t - t_hit) / 0.52, zeta=0.72, omega=11.0)
            is_done = t >= t_hit + 0.35
            bx = sx + 74
            bw = 740.0 * (0.86 + 0.14 * active)
            bh = 158.0
            brect = skia.Rect.MakeXYWH(bx, sy - bh * 0.5, bw, bh)
            brr = skia.RRect.MakeRectXY(brect, 18, 18)

            fill_col = IVORY if is_done else BG_MID
            txt_col = INK if is_done else IVORY
            sub_col = INK_MUTED if is_done else (150, 158, 162)

            c.drawRRect(brr, skia.Paint(Color=skia.Color(*fill_col, int(255 * alpha)), AntiAlias=True))
            c.drawRRect(brr, skia.Paint(Color=skia.Color(*(SAGE if is_done else COPPER), int(185 * alpha)),
                                        Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))

            # Left edge status bar inside strip
            c.drawRect(skia.Rect.MakeXYWH(bx, sy - bh * 0.5, 10, bh),
                       skia.Paint(Color=skia.Color(*(SAGE if is_done else COPPER), int(255 * alpha))))
            c.drawString(st_title, bx + 42, sy - 8, skia.Font(TF_MONO, 22),
                         skia.Paint(Color=skia.Color(*(SAGE if is_done else COPPER), int(255 * alpha)), AntiAlias=True))
            c.drawString(st_sub, bx + 42, sy + 36, skia.Font(TF_BOLD, 34),
                         skia.Paint(Color=skia.Color(*txt_col, int(255 * alpha)), AntiAlias=True))

            # Node circle on spine
            c.drawCircle(sx, sy, 28, skia.Paint(Color=skia.Color(*(SAGE if is_done else BG_DEEP), int(255 * alpha)), AntiAlias=True))
            c.drawCircle(sx, sy, 28, skia.Paint(Color=skia.Color(*(SAGE_HI if is_done else COPPER), int(255 * alpha)),
                                                Style=skia.Paint.kStroke_Style, StrokeWidth=3.5, AntiAlias=True))
            if is_done:
                draw_check_mark(c, sx, sy, 22, IVORY, alpha, 3.6)

    # ---------------- SCENE 4: END RESOLUTION (9.0 -> 12.0s) ----------------
    else:
        u = mh.spring((t - 9.0) / 0.85, zeta=0.76, omega=9.5)
        a = int(255 * min(1.0, (t - 9.0) / 0.40))

        # Converging architectural emblem (ivory ring + sage check mark!)
        em_y = H * 0.42
        c.drawCircle(W * 0.5, em_y, 118 * u, skia.Paint(Color=skia.Color(*SAGE, a), AntiAlias=True))
        c.drawCircle(W * 0.5, em_y, 146 * u, skia.Paint(Color=skia.Color(*COPPER, int(115 * u)),
                                                         Style=skia.Paint.kStroke_Style, StrokeWidth=2.5, AntiAlias=True))
        draw_check_mark(c, W * 0.5, em_y, 92 * u, IVORY, min(1.0, (t - 9.15) / 0.35), 9.0)

        # Clean memorable end typography (unbranded!)
        tu = mh.expo_out((t - 9.25) / 0.60)
        ta = int(255 * tu)
        f_end = skia.Font(TF_SERIF, 74)
        l1 = "From enquiry"
        l2 = "to action."
        c.drawString(l1, (W - f_end.measureText(l1)) * 0.5, H * 0.585 + (1 - tu) * 20, f_end,
                     skia.Paint(Color=skia.Color(*IVORY, ta), AntiAlias=True))
        c.drawString(l2, (W - f_end.measureText(l2)) * 0.5, H * 0.642 + (1 - tu) * 20, f_end,
                     skia.Paint(Color=skia.Color(*COPPER_HI, ta), AntiAlias=True))

        # Hairline copper rule underneath
        c.drawLine(W * 0.5 - 120 * tu, H * 0.682, W * 0.5 + 120 * tu, H * 0.682,
                   skia.Paint(Color=skia.Color(*COPPER, ta), StrokeWidth=2.5))


def render_video(out_mp4: Path, t_start: float, t_end: float, audio_path: Path | None, save_previews: list[float]):
    n = int(round((t_end - t_start) * FPS))
    cmd = ["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-"]
    if audio_path and audio_path.exists():
        cmd += ["-i", str(audio_path), "-map", "0:v:0", "-map", "1:a:0", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-shortest"]
    cmd += ["-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(out_mp4)]

    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for idx in range(n):
        t = t_start + idx / float(FPS)
        surf = skia.Surface(W, H)
        draw_frame(surf.getCanvas(), t)
        rgb = mh.apply_grain(mh.surface_to_rgb(surf), GRAIN)
        for pt in save_previews:
            if abs(t - pt) < (0.5 / FPS):
                tag = f"{int(round(pt * 100)):04d}"
                skia.Image.fromarray(
                    np.dstack([rgb, np.full((H, W, 1), 255, dtype=np.uint8)]),
                    colorType=skia.kRGBA_8888_ColorType,
                ).save(str(PREV_DIR / f"f_{tag}.png"), skia.kPNG)
        proc.stdin.write(rgb.tobytes())
    proc.stdin.close()
    ret = proc.wait()
    if ret != 0:
        sys.exit(ret)
    mb = out_mp4.stat().st_size / (1024 * 1024)
    print(f"RENDER_OK: {out_mp4} ({mb:.2f} MB, {n} frames)")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--proof", action="store_true", help="Render 3s hardest transition proof (2.0s-5.0s)")
    args = p.parse_args()
    if args.proof:
        render_video(OUT_DIR / "proof_transition_3s.mp4", 2.0, 5.0, None, [2.15, 2.60, 3.20, 4.10])
    else:
        audio = ASSETS / "master_audio_enquiry_12s.wav"
        if not audio.exists():
            print(
                f"ERROR: Missing audio file: {audio}\n"
                "Run build_audio.py first before rendering the full demo:\n"
                "  .\\.venv\\Scripts\\python.exe .\\examples\\03_enquiry_to_action_12s\\build_audio.py",
                file=sys.stderr,
            )
            sys.exit(1)
        render_video(OUT_DIR / "From-Enquiry-To-Action-12s.mp4", 0.0, DUR, audio, [0.90, 2.60, 4.10, 6.50, 8.10, 10.60])


if __name__ == "__main__":
    main()
