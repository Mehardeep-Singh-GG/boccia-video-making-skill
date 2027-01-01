#!/usr/bin/env python3
"""
ref3_3d_depth_orbit_template.py — Sanitized Portable Template
Archetype: Apple Vision Rotoscoped Foreground Athlete + 3-Plane 3D Z-Occluded Memory Orbit
           + Distance-Based Gaussian DOF Bokeh + Ambient Rim Light-Wrap + Cyan Negative Flash
           + Vertical Slot-Roll '2026 -> 2027' Flip.

Adapted from Boccia India's Ref3_3DDepthOrbit (Dha7KNVNqeS) & Recap V5.
Requires macOS mattes from scripts/apple_vision_segment.swift (or rembg/mediapipe on Windows).
Uses BOCCIA_WORKSPACE env var (or --root). Zero hardcoded secrets or user paths!
"""

import argparse
import math
import os
from pathlib import Path
import cv2
import numpy as np

W, H, FPS = 1080, 1920, 30
FOCAL = 1120.0
WORLD_SCALE = 0.78


def clamp01(x):
    return 0.0 if x < 0.0 else (1.0 if x > 1.0 else x)


def smoothstep(e0, e1, x):
    t = clamp01((x - e0) / (e1 - e0 + 1e-9))
    return t * t * (3.0 - 2.0 * t)


def ease_in_out_cubic(x):
    x = clamp01(x)
    return 4 * x * x * x if x < 0.5 else 1 - ((-2 * x + 2) ** 3) / 2


def clean_matte(mask_u8, fill_lower_holes=True):
    """Remove stray speckle components & fill wheelchair-spoke interior holes on lower half."""
    bw = (mask_u8 > 55).astype(np.uint8)
    num, labels, stats, _ = cv2.connectedComponentsWithStats(bw, connectivity=8)
    if num > 1:
        max_a = stats[1:, cv2.CC_STAT_AREA].max()
        keep = np.zeros(num, dtype=np.uint8)
        for i in range(1, num):
            if stats[i, cv2.CC_STAT_AREA] >= max(2500, int(max_a * 0.08)):
                keep[i] = 1
        keep_dil = cv2.dilate(keep[labels], cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (19, 19)))
        m = np.where(keep_dil > 0, mask_u8, 0).astype(np.uint8)
    else:
        m = mask_u8.copy()

    if fill_lower_holes:
        solid = (m > 78).astype(np.uint8) * 255
        closed = cv2.morphologyEx(solid, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (21, 21)))
        ff = closed.copy()
        cv2.floodFill(ff, np.zeros((H + 2, W + 2), dtype=np.uint8), (0, 0), 128)
        m = np.maximum(m, (ff == 0).astype(np.uint8) * 255)
        m[int(H * 0.50):, :] = np.maximum(m[int(H * 0.50):, :], (closed[int(H * 0.50):, :] > 0).astype(np.uint8) * 255)

    mf = np.clip((m.astype(np.float32) / 255.0 - 0.06) / 0.88, 0.0, 1.0)
    return cv2.GaussianBlur(mf, (0, 0), sigmaX=0.80, sigmaY=0.80)


def apply_ambient_rim_wrap(fg_hero, canvas_behind, hero_mt, strength=0.46):
    """Bleed soft glowing colors of orbiting memory cards around the athlete silhouette edges."""
    mt_blur = cv2.GaussianBlur(hero_mt, (0, 0), sigmaX=9.0, sigmaY=9.0)
    rim = np.clip(mt_blur - hero_mt * 0.72, 0.0, 1.0)[:, :, None] * strength
    bg_wrap = cv2.GaussianBlur(canvas_behind, (0, 0), sigmaX=12.0, sigmaY=12.0)
    return np.clip(fg_hero + (bg_wrap - fg_hero * 0.32) * rim * 0.48, 0.0, 255.0)


def apply_inner_gold_rim(fg_hero, hero_mt, flag_mix):
    """Subtle warm backlit key rim strictly INSIDE silhouette (zero outer ghosting!)."""
    eroded = cv2.erode(hero_mt, np.ones((7, 7), np.uint8))
    inner_rim = np.clip(hero_mt - eroded, 0.0, 1.0)[:, :, None] * 0.36 * flag_mix
    return np.clip(fg_hero + np.array([105.0, 195.0, 252.0], dtype=np.float32) * inner_rim, 0.0, 255.0)


def apply_cyan_negative_flash(canvas, t, t_center=1.04, half_win=0.09):
    """Signature Ref 3 electric ice-cyan/mint inverted shutter flash."""
    if abs(t - t_center) > half_win:
        return canvas
    p = clamp01(1.0 - abs(t - t_center) / half_win) ** 1.25
    inv_l = 255.0 - (canvas[:, :, 0] * 0.11 + canvas[:, :, 1] * 0.59 + canvas[:, :, 2] * 0.30)
    neg = np.stack([
        np.clip(inv_l * 0.96 + 38.0, 0, 255),
        np.clip(inv_l * 1.02 + 44.0, 0, 255),
        np.clip(inv_l * 0.72 + 12.0, 0, 255),
    ], axis=2)
    return canvas * (1.0 - p * 0.88) + neg * (p * 0.88)


def project_orbit_card(canvas_bgr_f, glow_acc_f, frame_bgr, soft_mask, card, t, bw_mix, focus_dist=2.55):
    """Project one 3D orbiting live-video card with distance-based Gaussian DOF bokeh + ambient glow."""
    age = t - card["t_spawn"]
    if age < 0 or age > card["t_life"]:
        return None
    z = card["z0"] - age * card["dz"]
    wx = card["wx0"] + age * card["drift_x"]
    wy = card["wy0"] + age * card["drift_y"]

    clear_prog = smoothstep(13.05, 15.80, t)
    if clear_prog > 0:
        wx += (1.0 if wx >= 0 else -1.0) * (clear_prog ** 1.65) * 2.55
        wy += (0.45 if wy > 0 else -0.45) * (clear_prog ** 1.85) * 0.65
        z -= clear_prog * 0.30
    if z < 0.65:
        return None

    opacity = (smoothstep(0.0, 0.28, age)
               * (1.0 - smoothstep(card["t_life"] - 0.85, card["t_life"], age))
               * smoothstep(0.65, 1.12, z)
               * (1.0 - smoothstep(4.55, 5.65, z) * 0.42)
               * (1.0 - smoothstep(13.25, 15.65, t)))
    if opacity < 0.02:
        return None

    hw = (card["w_base"] / 460.0) * WORLD_SCALE * 0.5 * card["scale_mul"]
    hh = (card["h_base"] / 460.0) * WORLD_SCALE * 0.5 * card["scale_mul"]
    yaw = -math.atan2(wx, max(1.0, z)) * 0.54
    pitch = math.atan2(wy, max(1.0, z)) * 0.24
    roll = math.radians(card["tilt_z"])

    cy, sy = math.cos(yaw), math.sin(yaw)
    cp, sp = math.cos(pitch), math.sin(pitch)
    cr, sr = math.cos(roll), math.sin(roll)
    R = (np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]], dtype=np.float32)
         @ np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]], dtype=np.float32)
         @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]], dtype=np.float32))

    corners = np.array([[-hw, -hh, 0], [hw, -hh, 0], [hw, hh, 0], [-hw, hh, 0]], dtype=np.float32)
    pts = []
    for p in corners:
        pw = R @ p + np.array([wx, wy, z], dtype=np.float32)
        if pw[2] < 0.35:
            return None
        pts.append([W * 0.5 + (pw[0] / pw[2]) * FOCAL, H * 0.5 + (pw[1] / pw[2]) * FOCAL])
    dst_pts = np.array(pts, dtype=np.float32)

    if z < focus_dist:
        blur_sigma = min(10.0, max(0.0, (focus_dist - z - 0.35) * 4.6))
    else:
        blur_sigma = min(10.0, max(0.0, (z - focus_dist - 0.45) * 2.5))

    img = np.clip((frame_bgr.astype(np.float32) - 128.0) * 1.09 + 135.0, 0.0, 255.0)
    if bw_mix > 0.005:
        gray = img[:, :, 0] * 0.114 + img[:, :, 1] * 0.587 + img[:, :, 2] * 0.299
        img = img * (1.0 - bw_mix) + np.stack([gray, gray, gray], axis=2) * bw_mix
    msk = soft_mask
    if blur_sigma > 0.65:
        img = cv2.GaussianBlur(img, (0, 0), sigmaX=blur_sigma, sigmaY=blur_sigma)
        msk = cv2.GaussianBlur(soft_mask, (0, 0), sigmaX=max(1.2, blur_sigma * 0.65), sigmaY=max(1.2, blur_sigma * 0.65))

    pad = int(blur_sigma * 2) + 10
    rx0 = max(0, int(math.floor(dst_pts[:, 0].min())) - pad)
    ry0 = max(0, int(math.floor(dst_pts[:, 1].min())) - pad)
    rx1 = min(W, int(math.ceil(dst_pts[:, 0].max())) + pad)
    ry1 = min(H, int(math.ceil(dst_pts[:, 1].max())) + pad)
    if rx1 - rx0 <= 2 or ry1 - ry0 <= 2:
        return None

    th, tw = frame_bgr.shape[:2]
    src_pts = np.array([[0, 0], [tw - 1, 0], [tw - 1, th - 1], [0, th - 1]], dtype=np.float32)
    Hm = cv2.getPerspectiveTransform(src_pts, dst_pts - np.array([rx0, ry0], dtype=np.float32))
    wi = cv2.warpPerspective(img, Hm, (rx1 - rx0, ry1 - ry0), flags=cv2.INTER_LINEAR, borderValue=(0, 0, 0))
    wm = cv2.warpPerspective(msk, Hm, (rx1 - rx0, ry1 - ry0), flags=cv2.INTER_LINEAR, borderValue=0.0)

    avg_bgr = np.mean(img[::8, ::8], axis=(0, 1))
    gs = (0.17 + 0.16 * bw_mix) * opacity * (0.65 + 0.35 * (1.0 - smoothstep(2.0, 5.0, z)))
    if gs > 0.01:
        gm = cv2.GaussianBlur(wm, (0, 0), sigmaX=13.0, sigmaY=13.0) * gs
        glow_acc_f[ry0:ry1, rx0:rx1] += gm[:, :, None] * avg_bgr[None, None, :]

    fog_t = smoothstep(2.8, 5.2, z) * 0.30
    wi = wi * (1.0 - fog_t) + np.array([28.0, 22.0, 16.0], dtype=np.float32) * fog_t
    alpha = (wm * opacity)[:, :, None]
    canvas_bgr_f[ry0:ry1, rx0:rx1] = canvas_bgr_f[ry0:ry1, rx0:rx1] * (1.0 - alpha) + wi * alpha
    return z


def main():
    parser = argparse.ArgumentParser(description="Ref 3 Apple Vision 3D Depth-Occluded Orbit Template")
    parser.add_argument("--root", type=Path, default=Path(os.environ.get("BOCCIA_WORKSPACE", ".")))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    print(f"Ref3 Depth Orbit Template ready | WORKSPACE={args.root}")
    print("Pipeline: 1) Build scripts/apple_vision_segment.swift -> 2) Export ffv1 gray mattes -> 3) Composite Plane 0/1/2/2.5/3.")
    print("Remember: sample rotoscoped hero plates STRICTLY nearest-frame (no frame-blend ghosting!).")


if __name__ == "__main__":
    main()
