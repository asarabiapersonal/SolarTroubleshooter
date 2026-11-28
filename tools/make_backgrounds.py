"""Render the soft ambient-light backgrounds (light + dark) used behind the glass panels.

Pre-rendering is much cheaper at runtime than live gradients or blur. Fine grain dithers the
gradients so they don't band on 8-bit displays.  Run:  py tools/make_backgrounds.py
"""
from pathlib import Path

import numpy as np
from PIL import Image

W, H = 1600, 1200
OUT = Path(__file__).resolve().parents[1] / "src" / "assets"


def hexrgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)


def render(base_top, base_bottom, lights, grain, name):
    y, x = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (y / (H - 1))[..., None]
    img = hexrgb(base_top) * (1 - t) + hexrgb(base_bottom) * t
    for cx, cy, r, color, strength in lights:          # soft pools of light (gaussian falloff)
        d2 = ((x - cx * W) ** 2 + (y - cy * H) ** 2) / (r * min(W, H)) ** 2
        a = (strength * np.exp(-d2 * 2.2))[..., None]
        img = img * (1 - a) + hexrgb(color) * a
    rng = np.random.default_rng(7)
    img += rng.normal(0, grain, img.shape[:2])[..., None]  # monochrome grain = dithering
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(OUT / name, quality=88, optimize=True)
    print(name, (OUT / name).stat().st_size // 1024, "KB")


# light: cool paper with teal / sky / amber daylight
render("#F3F6FA", "#E8EDF4", [
    (0.12, 0.10, 0.55, "#7FD6C2", 0.38),
    (0.88, 0.16, 0.60, "#9CC8F5", 0.42),
    (0.62, 0.92, 0.55, "#F8D59A", 0.30),
    (0.05, 0.80, 0.45, "#C9C3F7", 0.22),
], grain=1.6, name="bg_light.jpg")

# dark: deep navy with teal / blue / amber glows
render("#0B1320", "#070C15", [
    (0.12, 0.08, 0.60, "#0F766E", 0.42),
    (0.90, 0.18, 0.62, "#1D4ED8", 0.40),
    (0.66, 0.95, 0.55, "#B45309", 0.22),
    (0.04, 0.78, 0.45, "#4338CA", 0.22),
], grain=1.8, name="bg_dark.jpg")
