#!/usr/bin/env python3
"""
ref1_3d_video_cloud_template.py — Sanitized Portable Template
Archetype: Genuine 3D Pinhole Perspective Floating Video Cloud + Portal Zoom-Through
           + Rapid-Fire Beat-Locked Montage + Non-Looping Golden Flag Finale.

Adapted from Boccia India's Ref1_3DVideoCloud (DhcmLhEJYcW) & Recap V4 Grand Edition.
Uses BOCCIA_WORKSPACE env var (or --root) and bundled skill logos in ../../assets/logos/.
Zero hardcoded user paths or secrets!
"""

import argparse
import math
import os
import subprocess
import sys
import time
from pathlib import Path
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

SKILL_ROOT = Path(__file__).resolve().parent.parent.parent
DEFAULT_LOGOS = SKILL_ROOT / "assets" / "logos"

WIDTH, HEIGHT = 1080, 1920
FPS = 30
CAM_FX, CAM_FY = 1220.0, 1220.0
CAM_CX, CAM_CY = WIDTH / 2.0, HEIGHT / 2.0
HERO_Z, HERO_W, HERO_H = 8.40, 1.82, 2.28

DROP_FRAME = 209     # 6.967s
FINALE_FRAME = 359   # 11.967s
TOTAL_FRAMES = 435   # 14.500s CFR
FADE_START = 423


# ---------- 3D Rotation & Pinhole Camera ----------
def rot_x(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]], dtype=np.float64)


def rot_y(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], dtype=np.float64)


def rot_z(deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]], dtype=np.float64)


def camera_state(t, t_lock=5.65, t_end=DROP_FRAME / FPS):
    """Smooth continuous 3D fly-through dolly + quintic portal zoom into center hero card."""
    if t <= t_lock:
        u = max(0.0, t / t_lock)
        z_prog = 0.78 * u + 0.22 * (u ** 1.55)
        cam_z = -2.20 + 5.15 * z_prog
        cam_x = 0.19 * math.sin(2.0 * math.pi * t / 7.8)
        cam_y = 0.14 * math.sin(2.0 * math.pi * t / 6.3 + 0.8)
        yaw = -2.3 * math.sin(2.0 * math.pi * t / 8.4)
        pitch = 1.5 * math.sin(2.0 * math.pi * t / 7.0 + 0.5)
        roll = 0.75 * math.sin(2.0 * math.pi * t / 9.2)
    else:
        z0 = 2.95
        x0 = 0.19 * math.sin(2.0 * math.pi * t_lock / 7.8)
        y0 = 0.14 * math.sin(2.0 * math.pi * t_lock / 6.3 + 0.8)
        yaw0 = -2.3 * math.sin(2.0 * math.pi * t_lock / 8.4)
        pit0 = 1.5 * math.sin(2.0 * math.pi * t_lock / 7.0 + 0.5)
        rol0 = 0.75 * math.sin(2.0 * math.pi * t_lock / 9.2)

        u = min(1.0, (t - t_lock) / max(1e-4, t_end - t_lock))
        d_align = 1.0 - min(1.0, u / 0.68)
        d_align = d_align * d_align * (3.0 - 2.0 * d_align)
        cam_x, cam_y = x0 * d_align, y0 * d_align
        yaw, pitch, roll = yaw0 * d_align, pit0 * d_align, rol0 * d_align
        e = 0.28 * u + 0.72 * (u ** 2.55)
        cam_z = z0 + (HERO_Z - 1.22 - z0) * e

    pos = np.array([cam_x, cam_y, cam_z], dtype=np.float64)
    return pos, rot_z(roll) @ rot_x(pitch) @ rot_y(yaw)


def project_points(pts_world, cam_pos, R_cam):
    p_c = (R_cam.T @ (pts_world - cam_pos).T).T
    z = p_c[:, 2]
    u = CAM_FX * (p_c[:, 0] / z) + CAM_CX
    v = CAM_CY - CAM_FY * (p_c[:, 1] / z)
    return np.stack([u, v], axis=1).astype(np.float32), z


# ---------- Aspect-Safe Framing (Wide 16:9 Unclipped Fit!) ----------
def cover_crop(img, tw, th, crop_norm=(0, 0, 1, 1), focus=(0.5, 0.5)):
    h, w = img.shape[:2]
    sub = img[int(h * crop_norm[1]):int(h * crop_norm[3]), int(w * crop_norm[0]):int(w * crop_norm[2])]
    sh, sw = sub.shape[:2]
    target_ar, src_ar = tw / th, sw / sh
    if src_ar > target_ar:
        nw = int(round(sh * target_ar))
        lx = max(0, min(sw - nw, int(round(sw * focus[0])) - nw // 2))
        sub = sub[:, lx:lx + nw]
    else:
        nh = int(round(sw / target_ar))
        ly = max(0, min(sh - nh, int(round(sh * focus[1])) - nh // 2))
        sub = sub[ly:ly + nh, :]
    interp = cv2.INTER_AREA if (sub.shape[1] >= tw and sub.shape[0] >= th) else cv2.INTER_CUBIC
    return cv2.resize(sub, (tw, th), interpolation=interp)


def wide_cinema_fit(img, tw, th, focus=(0.5, 0.5)):
    """Place wide 16:9 team/podium clips completely unclipped inside 9:16 over dimmed blurred motion bg."""
    bg = cv2.GaussianBlur(cover_crop(img, tw, th, (0, 0, 1, 1), focus), (0, 0), 28.0).astype(np.float32) * 0.42
    h, w = img.shape[:2]
    fg_h = int(round(tw * h / w))
    fg = cv2.resize(img, (tw, fg_h), interpolation=cv2.INTER_CUBIC if w < tw else cv2.INTER_AREA).astype(np.float32)
    y0 = (th - fg_h) // 2
    alpha = np.ones((fg_h, 1, 1), dtype=np.float32)
    ramp = np.linspace(0.0, 1.0, 6, dtype=np.float32)[:, None, None]
    alpha[:6], alpha[-6:] = ramp, ramp[::-1]
    bg[y0:y0 + fg_h] = fg * alpha + bg[y0:y0 + fg_h] * (1.0 - alpha)
    return np.clip(bg, 0, 255).astype(np.uint8)


def composite_quad(canvas, src_img, dst_pts, z_cam, flash=0.0, is_hero=False, bg_haze=(24, 30, 26)):
    """Warp src_img into 3D-projected convex quad w/ 2x supersampled AA mask, AO shadow & white spawn flash."""
    sh, sw = src_img.shape[:2]
    pad = 16 if is_hero else 22
    x0 = max(0, int(math.floor(dst_pts[:, 0].min())) - pad)
    y0 = max(0, int(math.floor(dst_pts[:, 1].min())) - pad)
    x1 = min(WIDTH, int(math.ceil(dst_pts[:, 0].max())) + pad)
    y1 = min(HEIGHT, int(math.ceil(dst_pts[:, 1].max())) + pad)
    rw, rh = x1 - x0, y1 - y0
    if rw <= 2 or rh <= 2:
        return
    src_pts = np.array([[0, 0], [sw - 1, 0], [sw - 1, sh - 1], [0, sh - 1]], dtype=np.float32)
    dst_roi = dst_pts - np.array([x0, y0], dtype=np.float32)
    H = cv2.getPerspectiveTransform(src_pts, dst_roi)
    warped = cv2.warpPerspective(src_img, H, (rw, rh), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)

    ss = 2
    mask_ss = np.zeros((rh * ss, rw * ss), dtype=np.uint8)
    cv2.fillConvexPoly(mask_ss, np.round(dst_roi * ss).astype(np.int32), 255, lineType=cv2.LINE_AA)
    mask = cv2.resize(mask_ss, (rw, rh), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0

    w_f = warped.astype(np.float32)
    depth_fade = float(np.clip((z_cam - 7.8) / 14.0, 0.0, 0.14)) if not is_hero else 0.0
    if depth_fade > 0.002:
        w_f = w_f * (1.0 - depth_fade) + np.array(bg_haze, dtype=np.float32)[None, None, :] * depth_fade
    if flash > 0.004:
        w_f = w_f * (1.0 - flash) + 255.0 * flash

    roi = canvas[y0:y1, x0:x1].astype(np.float32)
    sh_alpha = 0.34 if not is_hero else float(np.clip((z_cam - 2.2) / 3.0, 0.0, 0.28))
    if sh_alpha > 0.02 and z_cam > 1.2:
        sh_m = np.zeros((rh, rw), dtype=np.uint8)
        cv2.fillConvexPoly(sh_m, np.round(dst_roi + np.array([6, 10], dtype=np.float32)).astype(np.int32), 255)
        sh_blur = cv2.GaussianBlur(sh_m.astype(np.float32) / 255.0, (0, 0), 8.0)
        roi *= (1.0 - np.clip(sh_blur * sh_alpha * (1.0 - mask * 0.99), 0.0, 1.0)[:, :, None])

    m3 = mask[:, :, None]
    canvas[y0:y1, x0:x1] = np.clip(w_f * m3 + roi * (1.0 - m3), 0, 255).astype(np.uint8)


def apply_rgb_punch(frame, shift_px=4):
    if shift_px <= 0:
        return frame
    out = frame.copy()
    out[:, shift_px:, 2] = frame[:, :-shift_px, 2]
    out[:, :-shift_px, 0] = frame[:, shift_px:, 0]
    return out


class ClipReader:
    def __init__(self, path, crop=(0, 0, 1, 1), t_start=0.1, t_end=3.9, speed=0.85, focus=(0.5, 0.5), wide_fit=False):
        self.path = str(path)
        self.crop, self.t_start, self.t_end = crop, t_start, t_end
        self.speed, self.focus, self.wide_fit = speed, focus, wide_fit
        self.cap = cv2.VideoCapture(self.path)
        if not self.cap.isOpened():
            raise RuntimeError(f"Cannot open clip: {self.path}")
        self.fps = self.cap.get(cv2.CAP_PROP_FPS) or 24.0
        self.span = max(0.25, t_end - t_start)
        self.last_idx, self.last_raw = -999, None

    def get_frame(self, local_t, tw, th, ping_pong=True, allow_wide_fit=False):
        eff = max(0.0, local_t * self.speed)
        if ping_pong:
            cyc = self.span * 2.0
            m = eff % cyc
            pos = m if m <= self.span else (cyc - m)
        else:
            pos = eff % self.span
        t_src = self.t_start + min(pos, self.span - 0.04)
        idx = int(round(t_src * self.fps))
        if idx != self.last_idx or self.last_raw is None:
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, idx)
            ok, frm = self.cap.read()
            if ok:
                self.last_raw, self.last_idx = frm, idx
        if allow_wide_fit and self.wide_fit and th > tw:
            return wide_cinema_fit(self.last_raw, tw, th, self.focus)
        return cover_crop(self.last_raw, tw, th, self.crop, self.focus)

    def release(self):
        self.cap.release()


def ffmpeg_pipe_cmd(out_mp4, audio_wav):
    return [
        "ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24",
        "-s", f"{WIDTH}x{HEIGHT}", "-r", str(FPS), "-i", "-",
        "-i", str(audio_wav), "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "slow", "-crf", "17",
        "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
        "-color_range", "tv", "-colorspace", "bt709",
        "-color_primaries", "bt709", "-color_trc", "bt709",
        "-x264-params", "colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off",
        "-r", str(FPS), "-fps_mode", "cfr",
        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-t", f"{TOTAL_FRAMES / FPS:.3f}",
        str(out_mp4),
    ]


def main():
    parser = argparse.ArgumentParser(description="Ref 1 3D Pinhole Video Cloud Template")
    parser.add_argument("--root", type=Path, default=Path(os.environ.get("BOCCIA_WORKSPACE", ".")))
    parser.add_argument("--audio", type=Path, required=False, help="Mastered -14.0 LUFS 48kHz WAV")
    parser.add_argument("--out", type=Path, default=Path("out_ref1_3d_cloud.mp4"))
    parser.add_argument("--dry-run", action="store_true", help="Print resolved config & exit")
    args = parser.parse_args()

    # Example screen placement — central corridor |x|<1.2, |y|<1.5 kept CLEAR before HERO_Z!
    screens_example = [
        ("HERO_BALL_SKY", 0.18, 0.00, 0.00, HERO_Z, HERO_W, HERO_H, 0.0, 0.0, 0.0, True),
        ("PILSEN_GOLD_WIDE", 0.28, 1.42, -1.92, 4.10, 1.84, 1.04, -5.0, -10.0, -1.0, False),
        ("ANJALI", 0.44, -1.48, 1.96, 4.55, 1.18, 1.42, 4.5, 11.0, 0.8, False),
    ]

    if args.dry_run or not args.audio:
        print(f"WORKSPACE_ROOT = {args.root}")
        print(f"LOGOS_DIR      = {DEFAULT_LOGOS} (exists={DEFAULT_LOGOS.exists()})")
        print(f"Screens sample = {len(screens_example)} | Drop @ f{DROP_FRAME} | Finale @ f{FINALE_FRAME}")
        print("Populate SCREENS_3D (28-40 cards) + RAPID_CUTS (sum == FINALE_FRAME - DROP_FRAME) and pass --audio <wav>.")
        return

    print(f"Ready to render {TOTAL_FRAMES}f ({TOTAL_FRAMES / FPS:.2f}s) -> {args.out}")
    print("Wire your synced ClipReader dictionary into the Phase 1-3 loop per references/04_3D_VFX_AND_EDITING_PLAYBOOK.md.")


if __name__ == "__main__":
    main()
