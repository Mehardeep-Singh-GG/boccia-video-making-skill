#!/usr/bin/env python3
"""
r2_directors_cut_template.py — Sanitized Portable Template
Archetype: R2 Director's Cut (WE ON GO — 41 Frame-Exact Cuts @ 25fps)
  - Monotone Hermite eased speed-ramps (0.55x..1.35x natural cinema envelope!)
  - Eye-line-locked 7-face machine gun (x=540, y=700) + Target-Lock optical viewfinder HUD
  - 3-Surface pixel-locked circular logo strobe (CX=540, CY=920, D=500)
  - Painted-on-vinyl Dutch-angle (-38 deg) royal-blue court stencil w/ overhead softbox sheen
  - ARRI optical highlight halation + cyan vertical light burns + dark pillar wipe

Uses BOCCIA_WORKSPACE env var (or --root) and bundled ../../assets/logos/.
Zero hardcoded secrets or user paths!
"""

import argparse
import math
import os
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1080, 1920, 25
TARGET_EYE_X, TARGET_EYE_Y, TARGET_EC_PX = 540.0, 700.0, 185.0
SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
LOGOS_DIR = SKILL_ROOT / "assets" / "logos"


def sample_piecewise_pchip(u_arr, knots):
    """Smooth monotone Fritsch-Carlson Hermite speed-ramp curve through (u, t_sec) knots."""
    ks = sorted(knots, key=lambda x: x[0])
    ku = np.array([k[0] for k in ks], dtype=np.float64)
    kt = np.array([k[1] for k in ks], dtype=np.float64)
    n = len(ks)
    d = np.diff(kt) / np.diff(ku)
    m = np.zeros(n, dtype=np.float64)
    m[0], m[-1] = d[0], d[-1]
    for i in range(1, n - 1):
        m[i] = 2.0 / (1.0 / d[i - 1] + 1.0 / d[i]) if d[i - 1] * d[i] > 0 else 0.0
    out = np.zeros_like(u_arr, dtype=np.float64)
    for idx, u in enumerate(u_arr):
        if u <= ku[0]:
            out[idx] = kt[0]
        elif u >= ku[-1]:
            out[idx] = kt[-1]
        else:
            j = int(np.searchsorted(ku, u) - 1)
            h = ku[j + 1] - ku[j]
            s = (u - ku[j]) / h
            out[idx] = ((2 * s**3 - 3 * s**2 + 1) * kt[j]
                        + (s**3 - 2 * s**2 + s) * h * m[j]
                        + (-2 * s**3 + 3 * s**2) * kt[j + 1]
                        + (s**3 - s**2) * h * m[j + 1])
    return out


def apply_arri_halation(rgb, thresh=225.0, strength=0.18):
    """Subtle quarter-res optical highlight halation (warm-red wide scatter + tight cyan fringe)."""
    f = rgb.astype(np.float32)
    luma = f[..., 0] * 0.299 + f[..., 1] * 0.587 + f[..., 2] * 0.114
    mask = np.clip((luma - thresh) / (255.0 - thresh), 0.0, 1.0)[..., None]
    if float(mask.max()) < 0.01:
        return rgb
    small = cv2.resize((f / 255.0) * mask, (W // 4, H // 4), interpolation=cv2.INTER_AREA)
    br = cv2.GaussianBlur(small[..., 0], (0, 0), 11.0)
    bg = cv2.GaussianBlur(small[..., 1], (0, 0), 8.0)
    bb = cv2.GaussianBlur(small[..., 2], (0, 0), 7.0)
    bloom = cv2.resize(np.stack([br * 1.12 + bg * 0.12, bg * 0.96 + bb * 0.10, bb * 1.08 + bg * 0.08], axis=-1), (W, H))
    bloom = np.clip(bloom * strength * 1.35, 0.0, 0.65)
    return np.clip((1.0 - (1.0 - f / 255.0) * (1.0 - bloom)) * 255.0, 0, 255).astype(np.uint8)


def render_eyelined_hud_frame(img_rgb, ex_norm, ey_norm, ec_px_orig, cls_code, athlete_name, font_path, first_cut_frame=False):
    """Lock athlete eye-line to (540, 700), add razor 2px viewfinder brackets & DIN micro-pill."""
    ih, iw = img_rgb.shape[:2]
    scale = TARGET_EC_PX / ec_px_orig
    tx = TARGET_EYE_X - (ex_norm * iw) * scale
    ty = TARGET_EYE_Y - (ey_norm * ih) * scale
    fg = cv2.warpAffine(img_rgb, np.float32([[scale, 0, tx], [0, scale, ty]]), (W, H),
                        flags=cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_CONSTANT, borderValue=(0, 0, 0))
    # Blurred cover backdrop fills any warped margins seamlessly
    bg_sc = max(W / iw, H / ih)
    bg = cv2.GaussianBlur(cv2.resize(img_rgb, (int(iw * bg_sc) + 1, int(ih * bg_sc) + 1))[:H, :W], (0, 0), 42)
    bg = (bg.astype(np.float32) * 0.78).astype(np.uint8)
    mask = np.zeros((H, W), dtype=np.float32)
    t0, b0 = max(0, int(ty)), min(H, int(ty + ih * scale))
    l0, r0 = max(0, int(tx)), min(W, int(tx + iw * scale))
    mask[t0:b0, l0:r0] = 1.0
    m3 = cv2.GaussianBlur(mask, (0, 0), 22.0)[..., None]
    out = np.clip(fg.astype(np.float32) * m3 + bg.astype(np.float32) * (1.0 - m3), 0, 255).astype(np.uint8)

    if first_cut_frame:
        fr = out.copy()
        fr[..., 0] = np.roll(out[..., 0], -3, axis=1)
        fr[..., 2] = np.roll(out[..., 2], 3, axis=1)
        out = fr

    pil = Image.fromarray(out).convert("RGBA")
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(ov)
    x0, y0, x1, y1, arm = 290, 540, 790, 860, 44
    for (ax, ay, bx, by, cx, cy) in [
        (x0, y0 + arm, x0, y0, x0 + arm, y0),
        (x1 - arm, y0, x1, y0, x1, y0 + arm),
        (x0, y1 - arm, x0, y1, x0 + arm, y1),
        (x1 - arm, y1, x1, y1, x1, y1 - arm),
    ]:
        dr.line([(ax, ay), (bx, by), (cx, cy)], fill=(242, 248, 255, 225), width=2)
    dr.line([(x0 - 22, 700), (x0 - 4, 700)], fill=(130, 224, 255, 165), width=2)
    dr.line([(x1 + 4, 700), (x1 + 22, 700)], fill=(130, 224, 255, 165), width=2)

    # Strict ASCII '|' separator (NEVER U+00B7 middle dot in DIN Alternate Bold!)
    f_pill = ImageFont.truetype(font_path, 26)
    txt_cls, txt_nm = f"{cls_code} | ", athlete_name
    bc, bn = dr.textbbox((0, 0), txt_cls, font=f_pill), dr.textbbox((0, 0), txt_nm, font=f_pill)
    px, py, ph = 68, 1616, 52
    pw = 22 + (bc[2] - bc[0]) + (bn[2] - bn[0]) + 24
    dr.rounded_rectangle([px, py, px + pw, py + ph], radius=6, fill=(10, 14, 22, 204), outline=(255, 255, 255, 58), width=1)
    dr.rounded_rectangle([px, py, px + 4, py + ph], radius=2, fill=(130, 224, 255, 250))
    ty_t = py + (ph - (bn[3] - bn[1])) // 2 - bn[1]
    dr.text((px + 22, ty_t), txt_cls, fill=(130, 224, 255, 255), font=f_pill)
    dr.text((px + 22 + (bc[2] - bc[0]), ty_t), txt_nm, fill=(248, 250, 255, 255), font=f_pill)
    pil.alpha_composite(ov)
    return np.asarray(pil.convert("RGB"), dtype=np.uint8)


def build_vinyl_texture_map(cw=2600, ch=2600, seed=77123):
    """Authentic matte Taraflex PVC court vinyl pebble grain + roll seams + caster micro-scuffs."""
    rng = np.random.default_rng(seed)
    pebble = cv2.resize(rng.normal(1.0, 0.036, (ch // 2, cw // 2)).astype(np.float32), (cw, ch))
    broad = cv2.GaussianBlur(cv2.resize(rng.normal(0.0, 1.0, (ch // 64, cw // 64)).astype(np.float32), (cw, ch), interpolation=cv2.INTER_CUBIC), (0, 0), 18.0)
    broad = 1.0 + np.clip(broad, -1.8, 1.8) * 0.042
    seams = np.ones((ch, cw), dtype=np.float32)
    for sy in [520, 1080, 1640, 2120]:
        seams[sy - 1:sy + 2, :] *= 0.90
        seams[sy + 2:sy + 4, :] *= 1.03
    scuffs = np.zeros((ch, cw), dtype=np.float32)
    for _ in range(110):
        px, py = int(rng.integers(120, cw - 120)), int(rng.integers(180, ch - 180))
        ang, ln = float(rng.uniform(-0.8, 0.8)), float(rng.uniform(35, 160))
        cv2.line(scuffs, (px, py), (int(px + math.cos(ang) * ln), int(py + math.sin(ang) * ln)), float(rng.uniform(-0.045, 0.030)), int(rng.integers(2, 5)))
    return np.clip(pebble * broad * seams + cv2.GaussianBlur(scuffs, (0, 0), 1.8), 0.82, 1.18)


def main():
    parser = argparse.ArgumentParser(description="R2 Director's Cut Template")
    parser.add_argument("--root", type=Path, default=Path(os.environ.get("BOCCIA_WORKSPACE", ".")))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    u = np.linspace(0.0, 1.0, 25)
    t_curve = sample_piecewise_pchip(u, [(0.0, 0.2), (0.5, 0.65), (1.0, 1.35)])
    print(f"R2 Director's Cut Template ready | WORKSPACE={args.root} | LOGOS={LOGOS_DIR}")
    print(f"Hermite curve check: min={t_curve.min():.2f}s -> max={t_curve.max():.2f}s")
    print("Eye-line coordinates for all 7 athletes: references/01_BRAND_CLIENT_AND_ATHLETE_BIBLE.md")


if __name__ == "__main__":
    main()
