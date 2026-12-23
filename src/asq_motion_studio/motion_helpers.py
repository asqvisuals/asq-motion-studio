"""Reusable 2D motion physics, easing, font loading, paper grain & Skia helpers."""
from __future__ import annotations

import math
import os
from pathlib import Path
import numpy as np
import skia
import uharfbuzz as hb


def resolve_font(env_var: str, windows_fallbacks: tuple[str, ...]) -> str:
    """Resolve font path via environment variable or standard Windows font directory."""
    override = os.environ.get(env_var)
    if override and Path(override).exists():
        return override
    win_fonts = Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts"
    for name in windows_fallbacks:
        cand = win_fonts / name
        if cand.exists():
            return str(cand)
    raise FileNotFoundError(
        f"No font found for {env_var}. Checked: {windows_fallbacks}. Set {env_var} to a valid TTF path."
    )


def load_typeface(env_var: str, windows_fallbacks: tuple[str, ...]) -> tuple[skia.Typeface, str]:
    path = resolve_font(env_var, windows_fallbacks)
    return skia.Typeface.MakeFromFile(path), path


def shape_glyph_count(font_path: str, text: str) -> int:
    """Verify text shaping with HarfBuzz and return shaped glyph count."""
    with open(font_path, "rb") as f:
        face = hb.Face(f.read())
    hb_font = hb.Font(face)
    hb_font.scale = (64, 64)
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(hb_font, buf)
    return len(buf.glyph_infos)


def spring(u: float, zeta: float = 0.74, omega: float = 11.5) -> float:
    """Damped harmonic spring easing in [0..1] (slight micro overshoot around 1.0)."""
    u = max(0.0, min(1.0, u))
    if u <= 0.0:
        return 0.0
    if u >= 1.0:
        return 1.0
    wd = omega * math.sqrt(max(1e-6, 1.0 - zeta * zeta))
    env = math.exp(-zeta * omega * u)
    return 1.0 - env * (math.cos(wd * u) + (zeta / math.sqrt(max(1e-6, 1.0 - zeta * zeta))) * math.sin(wd * u))


def expo_out(u: float) -> float:
    """Crisp exponential deceleration (Linear/Stripe/Vercel feel)."""
    u = max(0.0, min(1.0, u))
    return 1.0 if u == 1.0 else 1.0 - 2.0 ** (-10.0 * u)


def smoothstep(x: float, a: float, b: float) -> float:
    u = max(0.0, min(1.0, (x - a) / max(1e-6, b - a)))
    return u * u * (3.0 - 2.0 * u)


def lerp(a: float, b: float, u: float) -> float:
    return a + (b - a) * u


def make_paper_grain(height: int, width: int, strength: int = 7, seed: int = 108) -> np.ndarray:
    """Generate deterministic monochrome paper grain tile (int16)."""
    rng = np.random.default_rng(seed)
    return rng.integers(-strength, strength + 1, size=(height, width, 1), dtype=np.int16)


def apply_grain(rgb: np.ndarray, grain: np.ndarray) -> np.ndarray:
    return np.clip(rgb.astype(np.int16) + grain, 0, 255).astype(np.uint8)


def surface_to_rgb(surface: skia.Surface) -> np.ndarray:
    img = surface.makeImageSnapshot()
    return np.asarray(img.toarray(colorType=skia.kRGBA_8888_ColorType), dtype=np.uint8)[:, :, :3].copy()
