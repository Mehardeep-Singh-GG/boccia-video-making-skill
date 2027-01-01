#!/usr/bin/env python3
"""Generate an Apple/Nike Keynote-grade 3D Isometric Morning Call-Sheet Poster PNG
(1080x1920 @ 2x Retina = 2160x3840) for any day (1-8) of the
11th National Boccia Championships 2027 (AMTZ Campus, Visakhapatnam).

Renderer:
  Primary : Headless Google Chrome (HTML + CSS + precision 3D isometric SVG -> 2x Retina PNG)
  Fallback: Pillow (clean matte 1080x1920 poster if Chrome is unavailable on another machine)

Usage:
  python3 scripts/generate_daily_infographic.py --day 1 --out path/to/Day01.png
  python3 scripts/generate_daily_infographic.py --all --out-dir path/to/dir
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Portable Paths & Constants (ZERO hardcoded user home paths!)
# ---------------------------------------------------------------------------
SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
DEFAULT_DATA = SKILL_ROOT / "data" / "vizag_8day_plans.json"

WORKSPACE_ENV = os.environ.get("BOCCIA_WORKSPACE", "").strip()
LOGO_CANDIDATES: List[Path] = [
    SKILL_ROOT / "assets" / "boccia_india_circle_badge.png",
]
if WORKSPACE_ENV:
    LOGO_CANDIDATES.append(
        Path(WORKSPACE_ENV)
        / "04_WEBSITE_PHOTOS_AND_BRANDING"
        / "01_Logos_And_Brand_Assets"
        / "HD_Transparent_Logos"
        / "boccia_india_circle_badge.png"
    )

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    shutil.which("google-chrome") or "",
    shutil.which("chromium") or "",
    shutil.which("chromium-browser") or "",
]

# Design Tokens (Midnight-Obsidian Keynote Palette)
CANVAS_W = 1080
CANVAS_H = 1920

BG_HEX = "#090E1A"
CARD_HEX = "#111827"
GOLD_HEX = "#F5C85B"
CRIMSON_HEX = "#EF3340"
CYAN_HEX = "#38BDF8"
GREEN_HEX = "#34D399"
WHITE_HEX = "#F8FAFC"


def assert_no_banned_venue(text: str) -> str:
    if "expo city" in text.lower():
        raise ValueError(f"FORBIDDEN PHRASE 'EXPO CITY' detected: {text}")
    return text


def esc(text: str) -> str:
    return html.escape(assert_no_banned_venue(str(text)))


def find_chrome() -> Optional[str]:
    for cand in CHROME_CANDIDATES:
        if cand and os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None


def get_logo_data_uri() -> str:
    logo_path = next((p for p in LOGO_CANDIDATES if p.exists()), None)
    if not logo_path:
        return ""
    raw = logo_path.read_bytes()
    b64 = base64.b64encode(raw).decode("ascii")
    return f"data:image/png;base64,{b64}"


# ---------------------------------------------------------------------------
# Precision 3D Isometric Court Projector (World meters -> 992x540 SVG)
# World: wx in [0, 6.0] (left->right across Boxes 1-6)
#        wy in [0, 12.5] (0=Back Boundary far, 10.0=Throw Line, 12.5=Box rear near)
#        wz >= 0 upward from apron floor (slab top = 0.08, slab bottom = -0.58)
# ---------------------------------------------------------------------------
class IsoCourtProjector:
    def __init__(self, width: float = 992.0, height: float = 530.0):
        self.width = width
        self.height = height
        self.cx = 3.0
        self.cy = 6.25
        # Heroic 3/4 Keynote tilt (clean left-to-right readability + strong 3D depth)
        self.yaw = math.radians(-19.0)
        self.cos_y = math.cos(self.yaw)
        self.sin_y = math.sin(self.yaw)
        self.squash = 0.455       # vertical tilt compression (~27° elevation)
        self.persp = 0.0175       # subtle cinema perspective foreshortening
        self.scale = 57.5         # px per meter
        self.z_scale = 54.0       # px per vertical meter
        self.ox = width * 0.505
        self.oy = height * 0.545

    def project(self, wx: float, wy: float, wz: float = 0.0) -> Tuple[float, float, float]:
        dx = wx - self.cx
        dy = wy - self.cy
        rx = dx * self.cos_y - dy * self.sin_y
        ry = dx * self.sin_y + dy * self.cos_y
        # Slight perspective convergence toward back (negative ry is farther)
        pf = 1.0 / (1.0 - self.persp * ry)
        sx = self.ox + rx * self.scale * pf
        sy = self.oy + ry * self.scale * self.squash * pf - wz * self.z_scale * pf
        return sx, sy, ry

    def poly_str(self, pts_3d: List[Tuple[float, float, float]]) -> str:
        return " ".join(f"{self.project(x, y, z)[0]:.1f},{self.project(x, y, z)[1]:.1f}" for x, y, z in pts_3d)

    def plane_matrix(self, wx: float, wy: float, wz: float, unit_u: float = 1.0, unit_v: float = 1.0) -> str:
        """Affine SVG matrix(a,b,c,d,e,f) aligning local text/graphics flat on the 3D court plane."""
        p0 = self.project(wx, wy, wz)
        pu = self.project(wx + unit_u, wy, wz)
        pv = self.project(wx, wy + unit_v, wz)
        a = (pu[0] - p0[0]) / unit_u
        b = (pu[1] - p0[1]) / unit_u
        c = (pv[0] - p0[0]) / unit_v
        d = (pv[1] - p0[1]) / unit_v
        return f"matrix({a:.4f},{b:.4f},{c:.4f},{d:.4f},{p0[0]:.2f},{p0[1]:.2f})"


def _map_norm_to_court(nx: float, ny: float) -> Tuple[float, float]:
    """Map normalized [0..1] apron coords from JSON directly into meters."""
    return (-0.75 + nx * 7.50, -0.55 + ny * 13.60)


def _camera_svg_icon(kind: str, cx: float, cy: float) -> str:
    if kind == "gopro":
        # Crisp white mini action camera icon centered at (cx, cy)
        return (
            f'<g transform="translate({cx - 10:.1f},{cy - 8:.1f})">'
            '<rect x="0" y="2" width="20" height="13" rx="3.2" fill="#FFFFFF"/>'
            '<rect x="3" y="0" width="5.5" height="2.4" rx="1" fill="#FFFFFF"/>'
            '<circle cx="13.5" cy="8.5" r="4.1" fill="#EF3340"/>'
            '<circle cx="13.5" cy="8.5" r="2.2" fill="#090E1A"/>'
            '<circle cx="12.7" cy="7.7" r="0.8" fill="#FFFFFF" opacity="0.85"/>'
            '<rect x="2.8" y="5.2" width="4.4" height="3.8" rx="0.8" fill="#090E1A" opacity="0.72"/>'
            '</g>'
        )
    if kind == "dslr":
        # Crisp dark mini DSLR camera icon centered at (cx, cy)
        return (
            f'<g transform="translate({cx - 11:.1f},{cy - 8:.1f})">'
            '<path d="M7.2 0.8h7.6l1.6 2.6H20a2 2 0 0 1 2 2v8.2a2 2 0 0 1-2 2H2a2 2 0 0 1-2-2V5.4a2 2 0 0 1 2-2h3.6l1.6-2.6z" fill="#090E1A"/>'
            '<circle cx="11" cy="9.4" r="4.2" fill="#F5C85B"/>'
            '<circle cx="11" cy="9.4" r="2.4" fill="#090E1A"/>'
            '<circle cx="9.9" cy="8.3" r="0.9" fill="#FFFFFF" opacity="0.9"/>'
            '<circle cx="17.8" cy="6.1" r="1.1" fill="#F5C85B"/>'
            '</g>'
        )
    # iPhone 17 icon
    return (
        f'<g transform="translate({cx - 6.5:.1f},{cy - 10:.1f})">'
        '<rect x="0" y="0" width="13" height="20" rx="2.8" fill="#090E1A"/>'
        '<rect x="1.6" y="1.8" width="9.8" height="16.4" rx="1.7" fill="#38BDF8" opacity="0.35"/>'
        '<rect x="4.1" y="2.8" width="4.8" height="1.4" rx="0.7" fill="#090E1A"/>'
        '<circle cx="6.5" cy="11.2" r="2.2" fill="#FFFFFF" opacity="0.9"/>'
        '</g>'
    )


def _render_boccia_ball(
    proj: IsoCourtProjector,
    wx: float,
    wy: float,
    wz_floor: float,
    color_kind: str,
    radius_m: float = 0.27,
) -> str:
    """Render a photoreal 3D shaded Boccia sphere with grounded shadow."""
    sx, sy, _ = proj.project(wx, wy, wz_floor + radius_m * 0.92)
    gx, gy, _ = proj.project(wx, wy, wz_floor)
    pf = 1.0 / (1.0 - proj.persp * ((wx - proj.cx) * proj.sin_y + (wy - proj.cy) * proj.cos_y))
    r = radius_m * proj.scale * pf
    grad_id = f"ball-{color_kind}"
    # Ground shadow slightly offset away from top-left studio light
    sh_rx = r * 1.18
    sh_ry = r * 0.56
    return (
        f'<g class="ball-group">'
        f'<ellipse cx="{gx + r * 0.26:.1f}" cy="{gy + r * 0.12:.1f}" rx="{sh_rx:.1f}" ry="{sh_ry:.1f}" '
        f'fill="rgba(3,7,18,0.58)" filter="url(#soft-blur-sm)"/>'
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill="url(#{grad_id})"/>'
        f'<circle cx="{sx:.1f}" cy="{sy:.1f}" r="{r:.1f}" fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="0.9"/>'
        f'<ellipse cx="{sx - r * 0.30:.1f}" cy="{sy - r * 0.32:.1f}" rx="{r * 0.28:.1f}" ry="{r * 0.19:.1f}" '
        f'transform="rotate(-28 {sx - r * 0.30:.1f} {sy - r * 0.32:.1f})" fill="rgba(255,255,255,0.72)"/>'
        f'</g>'
    )


def _render_podium_3d(proj: IsoCourtProjector, bx: float, by: float, z0: float) -> str:
    """Extruded 3-step championship Gold/Silver/Bronze podium behind the court."""
    steps = [
        # (offset_x, width, depth, height, top_col, front_col, side_col, num)
        (-1.12, 1.05, 0.90, 0.62, "#CBD5E1", "#64748B", "#475569", "2"),
        (0.00, 1.14, 0.96, 1.02, "#FDE68A", "#D9A438", "#9F711E", "1"),
        (1.16, 1.05, 0.90, 0.44, "#E2A27A", "#B46A3E", "#7C4221", "3"),
    ]
    parts = ['<g class="prop-podium">']
    for ox, w, d, h, top_c, front_c, side_c, num in steps:
        x0, x1 = bx + ox - w / 2, bx + ox + w / 2
        y0, y1 = by - d / 2, by + d / 2
        # Soft ground shadow
        parts.append(
            f'<polygon points="{proj.poly_str([(x0+0.12,y0+0.12,z0),(x1+0.18,y0+0.12,z0),(x1+0.18,y1+0.18,z0),(x0+0.12,y1+0.18,z0)])}" '
            'fill="rgba(3,7,18,0.52)" filter="url(#soft-blur-sm)"/>'
        )
        # Front face (y1)
        parts.append(
            f'<polygon points="{proj.poly_str([(x0,y1,z0),(x1,y1,z0),(x1,y1,z0+h),(x0,y1,z0+h)])}" '
            f'fill="{front_c}" stroke="rgba(255,255,255,0.16)" stroke-width="0.9"/>'
        )
        # Right face (x1)
        parts.append(
            f'<polygon points="{proj.poly_str([(x1,y0,z0),(x1,y1,z0),(x1,y1,z0+h),(x1,y0,z0+h)])}" '
            f'fill="{side_c}" stroke="rgba(255,255,255,0.10)" stroke-width="0.8"/>'
        )
        # Top face (z0+h)
        parts.append(
            f'<polygon points="{proj.poly_str([(x0,y0,z0+h),(x1,y0,z0+h),(x1,y1,z0+h),(x0,y1,z0+h)])}" '
            f'fill="{top_c}" stroke="rgba(255,255,255,0.55)" stroke-width="1"/>'
        )
        # Number on front face
        nx, ny, _ = proj.project(bx + ox, y1 + 0.01, z0 + h * 0.50)
        parts.append(
            f'<text x="{nx:.1f}" y="{ny:.1f}" text-anchor="middle" dominant-baseline="central" '
            f'font-size="18" font-weight="900" fill="#090E1A" opacity="0.82">{num}</text>'
        )
    parts.append("</g>")
    return "\n".join(parts)


def _render_bc3_ramp_3d(proj: IsoCourtProjector, z0: float) -> str:
    """Sleek miniature 3D aluminum BC3 ramp chute resting at Box 3."""
    x_l, x_r = 2.28, 2.74
    y_back, y_front = 11.45, 9.75
    h_back, h_front = 0.92, 0.14
    parts = [
        '<g class="prop-ramp">',
        f'<polygon points="{proj.poly_str([(x_l+0.15,y_back,z0),(x_r+0.15,y_back,z0),(x_r+0.15,y_front,z0),(x_l+0.15,y_front,z0)])}" fill="rgba(3,7,18,0.45)" filter="url(#soft-blur-sm)"/>',
        # Stand legs
        f'<line x1="{proj.project(x_l+0.05,y_back-0.15,z0)[0]:.1f}" y1="{proj.project(x_l+0.05,y_back-0.15,z0)[1]:.1f}" x2="{proj.project(x_l+0.05,y_back-0.15,z0+h_back)[0]:.1f}" y2="{proj.project(x_l+0.05,y_back-0.15,z0+h_back)[1]:.1f}" stroke="#CBD5E1" stroke-width="3"/>',
        f'<line x1="{proj.project(x_r-0.05,y_back-0.15,z0)[0]:.1f}" y1="{proj.project(x_r-0.05,y_back-0.15,z0)[1]:.1f}" x2="{proj.project(x_r-0.05,y_back-0.15,z0+h_back)[0]:.1f}" y2="{proj.project(x_r-0.05,y_back-0.15,z0+h_back)[1]:.1f}" stroke="#94A3B8" stroke-width="3"/>',
        # Side skirt
        f'<polygon points="{proj.poly_str([(x_r,y_back,z0+h_back),(x_r,y_front,z0+h_front),(x_r,y_front,z0+h_front+0.18),(x_r,y_back,z0+h_back+0.18)])}" fill="#64748B" stroke="#E2E8F0" stroke-width="0.9"/>',
        # Chute bed
        f'<polygon points="{proj.poly_str([(x_l,y_back,z0+h_back),(x_r,y_back,z0+h_back),(x_r,y_front,z0+h_front),(x_l,y_front,z0+h_front)])}" fill="url(#ramp-metal)" stroke="#F8FAFC" stroke-width="1.2"/>',
        # Left raised rail
        f'<polygon points="{proj.poly_str([(x_l,y_back,z0+h_back),(x_l,y_front,z0+h_front),(x_l,y_front,z0+h_front+0.17),(x_l,y_back,z0+h_back+0.17)])}" fill="#94A3B8" stroke="#FFFFFF" stroke-width="0.9"/>',
        '</g>',
    ]
    return "\n".join(parts)


def _render_balcony_ledge(proj: IsoCourtProjector, z_top: float = 2.15) -> str:
    """Subtle floating glass mezzanine ledge behind the back-right corner for G7 clamp."""
    pts_floor = [(3.4, -1.05, z_top), (6.85, -1.05, z_top), (6.85, -0.35, z_top), (3.4, -0.35, z_top)]
    pts_rail = [(3.4, -0.35, z_top), (6.85, -0.35, z_top), (6.85, -0.35, z_top + 0.42), (3.4, -0.35, z_top + 0.42)]
    p_l = proj.project(3.65, -0.35, z_top + 0.19)
    return (
        '<g class="prop-balcony">'
        f'<polygon points="{proj.poly_str(pts_floor)}" fill="rgba(148,163,184,0.16)" stroke="rgba(255,255,255,0.28)" stroke-width="1.1"/>'
        f'<polygon points="{proj.poly_str(pts_rail)}" fill="rgba(56,189,248,0.08)" stroke="rgba(226,232,240,0.40)" stroke-width="1.1"/>'
        f'<text x="{p_l[0] + 6:.1f}" y="{p_l[1]:.1f}" font-size="10.5" font-weight="800" letter-spacing="1.4" fill="rgba(226,232,240,0.72)">BALCONY</text>'
        '</g>'
    )


def _render_floating_pin(
    proj: IsoCourtProjector,
    wx: float,
    wy: float,
    wz_floor: float,
    wz_pin: float,
    code: str,
    short_label: str,
    accent: str,
    kind: str,
    label_side: str = "right",
    y_nudge: float = 0.0,
) -> str:
    """Elevated 3D camera pin with glowing vertical drop-stem, anchor ring & non-overlapping pill."""
    fx, fy, _ = proj.project(wx, wy, wz_floor)
    px, py, _ = proj.project(wx, wy, wz_pin)
    py += y_nudge

    # Clean 2-word label pill (preserve lowercase 'i' in iP17!)
    text_str = f"{code} {short_label.upper()}".strip()
    pill_w = max(92, len(text_str) * 9.0 + 28)
    pill_h = 30
    gap = 26

    if label_side == "left":
        lx = px - gap - pill_w
        stem_x = lx + pill_w
        text_x = lx + pill_w / 2
    elif label_side == "top":
        lx = px - pill_w / 2
        ly = py - 52
        stem_x = px
        text_x = px
        return _compose_pin_svg(fx, fy, px, py, lx, ly, pill_w, pill_h, text_x, ly + pill_h / 2, text_str, accent, kind, top_mode=True)
    else:
        lx = px + gap
        stem_x = lx
        text_x = lx + pill_w / 2

    ly = py - pill_h / 2
    # Keep pill strictly inside SVG 992px width
    if lx < 12:
        lx = 12
        text_x = lx + pill_w / 2
    elif lx + pill_w > 980:
        lx = 980 - pill_w
        text_x = lx + pill_w / 2

    return _compose_pin_svg(fx, fy, px, py, lx, ly, pill_w, pill_h, text_x, py, text_str, accent, kind, top_mode=False)


def _compose_pin_svg(
    fx: float, fy: float, px: float, py: float,
    lx: float, ly: float, pill_w: float, pill_h: float,
    text_x: float, text_y: float, text_str: str,
    accent: str, kind: str, top_mode: bool = False
) -> str:
    stem_connect = (
        f'<line x1="{px:.1f}" y1="{py - 19:.1f}" x2="{px:.1f}" y2="{ly + pill_h:.1f}" stroke="{accent}" stroke-width="1.6" opacity="0.78"/>'
        if top_mode
        else f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{(lx + pill_w) if lx < px else lx:.1f}" y2="{py:.1f}" stroke="{accent}" stroke-width="1.6" opacity="0.78"/>'
    )
    badge_bg = accent
    return (
        f'<g class="cam-pin">'
        # Anchor ring flat on court floor
        f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="12" ry="6.2" fill="{accent}" opacity="0.22"/>'
        f'<ellipse cx="{fx:.1f}" cy="{fy:.1f}" rx="6.5" ry="3.3" fill="none" stroke="{accent}" stroke-width="2.1"/>'
        f'<circle cx="{fx:.1f}" cy="{fy:.1f}" r="2.2" fill="#FFFFFF"/>'
        # Glowing vertical drop-stem
        f'<line x1="{fx:.1f}" y1="{fy:.1f}" x2="{px:.1f}" y2="{py:.1f}" stroke="{accent}" stroke-width="2.2" stroke-dasharray="3.5 3.5" opacity="0.82"/>'
        # Connector into pill
        f'{stem_connect}'
        # Label pill
        f'<rect x="{lx:.1f}" y="{ly:.1f}" width="{pill_w:.1f}" height="{pill_h:.1f}" rx="9" '
        f'fill="rgba(9,14,26,0.92)" stroke="{accent}" stroke-width="1.6"/>'
        f'<text x="{text_x:.1f}" y="{text_y + 0.5:.1f}" text-anchor="middle" dominant-baseline="central" '
        f'font-size="13.5" font-weight="800" letter-spacing="0.9" fill="#F8FAFC">{esc(text_str)}</text>'
        # Floating 3D puck with soft rim shadow
        f'<circle cx="{px:.1f}" cy="{py + 2:.1f}" r="20" fill="rgba(0,0,0,0.45)" filter="url(#soft-blur-xs)"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="19" fill="{badge_bg}" stroke="#FFFFFF" stroke-width="2.2"/>'
        f'<circle cx="{px:.1f}" cy="{py:.1f}" r="18" fill="url(#puck-gloss)"/>'
        f'{_camera_svg_icon(kind, px, py)}'
        f'</g>'
    )


def build_isometric_court_svg(day_data: Dict[str, Any]) -> str:
    proj = IsoCourtProjector(992.0, 530.0)
    poster = day_data.get("poster", {})
    cd = day_data["court_diagram"]
    z_apron = 0.0
    z_deck = 0.075
    z_bot = -0.62

    # Slab corners (outer apron surround)
    ax0, ax1 = -0.82, 6.82
    ay0, ay1 = -0.62, 13.15

    # Soft cast shadow below the whole floating 3D court slab
    sh_pts = proj.poly_str([
        (ax0 + 0.35, ay0 + 0.40, z_bot - 0.12),
        (ax1 + 0.55, ay0 + 0.40, z_bot - 0.12),
        (ax1 + 0.55, ay1 + 0.65, z_bot - 0.12),
        (ax0 + 0.35, ay1 + 0.65, z_bot - 0.12),
    ])

    # Apron extruded walls (front face ay1, left face ax0, right face ax1)
    wall_front = proj.poly_str([(ax0, ay1, z_bot), (ax1, ay1, z_bot), (ax1, ay1, z_apron), (ax0, ay1, z_apron)])
    wall_left = proj.poly_str([(ax0, ay0, z_bot), (ax0, ay1, z_bot), (ax0, ay1, z_apron), (ax0, ay0, z_apron)])
    wall_right = proj.poly_str([(ax1, ay0, z_bot), (ax1, ay1, z_bot), (ax1, ay1, z_apron), (ax1, ay0, z_apron)])
    apron_top = proj.poly_str([(ax0, ay0, z_apron), (ax1, ay0, z_apron), (ax1, ay1, z_apron), (ax0, ay1, z_apron)])

    # Inner stepped court deck (6.0 x 12.5m raised Taraflex mat)
    deck_front = proj.poly_str([(0, 12.5, z_apron), (6, 12.5, z_apron), (6, 12.5, z_deck), (0, 12.5, z_deck)])
    deck_left = proj.poly_str([(0, 0, z_apron), (0, 12.5, z_apron), (0, 12.5, z_deck), (0, 0, z_deck)])
    deck_right = proj.poly_str([(6, 0, z_apron), (6, 12.5, z_apron), (6, 12.5, z_deck), (6, 0, z_deck)])

    # Court zones on z_deck
    live_poly = proj.poly_str([(0, 0, z_deck), (6, 0, z_deck), (6, 10, z_deck), (0, 10, z_deck)])
    v_poly = proj.poly_str([(0, 10, z_deck), (0, 8.5, z_deck), (3, 7.0, z_deck), (6, 8.5, z_deck), (6, 10, z_deck)])
    box_poly = proj.poly_str([(0, 10, z_deck), (6, 10, z_deck), (6, 12.5, z_deck), (0, 12.5, z_deck)])

    # Subtle Taraflex micro-grid tiles for authentic tactile floor feel
    grid_lines = []
    for gx in range(1, 6):
        p1 = proj.project(gx, 0, z_deck)
        p2 = proj.project(gx, 10, z_deck)
        grid_lines.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="rgba(255,255,255,0.065)" stroke-width="1"/>')
    for gy in (2.0, 4.0, 6.0, 8.0):
        p1 = proj.project(0, gy, z_deck)
        p2 = proj.project(6, gy, z_deck)
        grid_lines.append(f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="rgba(255,255,255,0.065)" stroke-width="1"/>')

    # Crisp White Court Lines
    outer_line = proj.poly_str([(0, 0, z_deck), (6, 0, z_deck), (6, 12.5, z_deck), (0, 12.5, z_deck)])
    tl_p1, tl_p2 = proj.project(0, 10, z_deck), proj.project(6, 10, z_deck)
    v1, v2, v3 = proj.project(0, 8.5, z_deck), proj.project(3, 7.0, z_deck), proj.project(6, 8.5, z_deck)
    box_divs = []
    for i in range(1, 6):
        bp1, bp2 = proj.project(i, 10, z_deck), proj.project(i, 12.5, z_deck)
        box_divs.append(f'<line x1="{bp1[0]:.1f}" y1="{bp1[1]:.1f}" x2="{bp2[0]:.1f}" y2="{bp2[1]:.1f}" stroke="rgba(248,250,252,0.88)" stroke-width="2.2"/>')

    # Flat perspective-aligned Box 1..6 numbers on floor
    box_nums = []
    for i in range(6):
        m = proj.plane_matrix(i + 0.5, 11.35, z_deck + 0.005, 1.0, 1.0)
        box_nums.append(
            f'<g transform="{m}">'
            f'<text x="0" y="0" text-anchor="middle" dominant-baseline="central" '
            f'font-size="0.98" font-weight="900" fill="rgba(248,250,252,0.92)" font-family="-apple-system, Helvetica Neue, Arial, sans-serif">{i+1}</text>'
            f'</g>'
        )

    # 35cm Target Cross (+) at (3.0, 5.0)
    cs = 0.34
    cross_sq = proj.poly_str([(3 - cs, 5 - cs, z_deck), (3 + cs, 5 - cs, z_deck), (3 + cs, 5 + cs, z_deck), (3 - cs, 5 + cs, z_deck)])
    cx1, cx2 = proj.project(3 - 0.22, 5, z_deck), proj.project(3 + 0.22, 5, z_deck)
    cy1, cy2 = proj.project(3, 5 - 0.22, z_deck), proj.project(3, 5 + 0.22, z_deck)

    # Subtle floor label painted strictly inside boundary lines
    m_back = proj.plane_matrix(3.0, 1.38, z_deck + 0.005, 1.0, 1.0)
    floor_lbl = (
        f'<g transform="{m_back}">'
        '<text x="0" y="0" text-anchor="middle" dominant-baseline="central" '
        'font-size="0.29" font-weight="700" letter-spacing="0.05" fill="rgba(219,234,254,0.52)">LIVE COURT · 12.5 × 6.0m</text>'
        '</g>'
    )

    # Subtle edge trim line on front slab bevel
    rim_front = proj.poly_str([(ax0, ay1, z_apron), (ax1, ay1, z_apron)])
    rim_left = proj.poly_str([(ax0, ay0, z_apron), (ax0, ay1, z_apron)])

    # Optional hero 3D props tailored per day!
    hero_prop = poster.get("hero_prop", "")
    props_svg = []
    if any(m["id"] == "G7" for m in cd.get("gopro_mounts", [])):
        props_svg.append(_render_balcony_ledge(proj, 1.65))
    if hero_prop == "podium":
        props_svg.append(_render_podium_3d(proj, 2.25, -1.75, z_apron))
    elif hero_prop == "ramp":
        props_svg.append(_render_bc3_ramp_3d(proj, z_deck))
    elif hero_prop == "huddle_ring":
        hx, hy, _ = proj.project(3.0, 5.2, z_deck + 0.01)
        props_svg.append(
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="56" ry="26" fill="rgba(239,51,64,0.14)" stroke="#EF3340" stroke-width="2.2" stroke-dasharray="6 5"/>'
            f'<ellipse cx="{hx:.1f}" cy="{hy:.1f}" rx="74" ry="34" fill="none" stroke="rgba(245,200,91,0.55)" stroke-width="1.4"/>'
        )
    elif hero_prop == "vfx_plate":
        # Highlighted clean VFX plate glowing target strip along V-Line
        vp1 = proj.poly_str([(2.2, 10.0, z_deck + 0.01), (3.8, 10.0, z_deck + 0.01), (3.8, 7.0, z_deck + 0.01), (2.2, 7.0, z_deck + 0.01)])
        props_svg.append(f'<polygon points="{vp1}" fill="rgba(56,189,248,0.13)" stroke="rgba(56,189,248,0.60)" stroke-width="1.5" stroke-dasharray="5 4"/>')

    # Glowing Cyan Gimbal Glide Arrow Ribbons right on the court edge!
    gimbal_svg = []
    for idx, gp in enumerate(cd.get("gimbal_paths", [])):
        pts_m = [_map_norm_to_court(p[0], p[1]) for p in gp["points"]]
        if len(pts_m) < 2:
            continue
        pts_2d = [proj.project(x, y, z_deck + 0.14) for x, y in pts_m]
        if len(pts_2d) == 2:
            (x1, y1, _), (x2, y2, _) = pts_2d
            mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 8
            d = f"M {x1:.1f} {y1:.1f} Q {mx:.1f} {my:.1f} {x2:.1f} {y2:.1f}"
        else:
            d = "M " + f"{pts_2d[0][0]:.1f} {pts_2d[0][1]:.1f}"
            for p in pts_2d[1:]:
                d += f" L {p[0]:.1f} {p[1]:.1f}"
        gimbal_svg.append(
            f'<g class="gimbal-path">'
            f'<path d="{d}" fill="none" stroke="rgba(56,189,248,0.28)" stroke-width="12" stroke-linecap="round" stroke-linejoin="round"/>'
            f'<path d="{d}" fill="none" stroke="#38BDF8" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round" '
            f'stroke-dasharray="10 7" marker-end="url(#cyan-arrow)"/>'
            f'<circle cx="{pts_2d[0][0]:.1f}" cy="{pts_2d[0][1]:.1f}" r="5.5" fill="#38BDF8" stroke="#090E1A" stroke-width="1.8"/>'
            f'</g>'
        )

    # Active 3D Boccia Balls layout (painter-sorted back-to-front by ry)
    default_balls = [
        (3.05, 4.95, "jack", 0.25),
        (2.45, 5.55, "red", 0.27),
        (3.55, 5.20, "blue", 0.27),
        (2.75, 4.32, "blue", 0.27),
        (3.38, 6.20, "red", 0.27),
        (2.86, 8.85, "red", 0.29),   # rolling hero red ball entering from Box 3!
        (4.15, 4.65, "blue", 0.27),
    ]
    ball_specs = poster.get("balls", default_balls)

    # Subtle glowing rolling arc trail from Box 3 to hero rolling ball!
    roll_trail = ""
    if poster.get("show_roll_trail", True):
        r0 = proj.project(2.50, 10.60, z_deck + 0.03)
        r1 = proj.project(2.86, 8.85, z_deck + 0.03)
        r2 = proj.project(3.05, 5.15, z_deck + 0.03)
        roll_trail = (
            f'<path d="M {r0[0]:.1f} {r0[1]:.1f} Q {(r0[0]+r1[0])/2+8:.1f} {(r0[1]+r1[1])/2:.1f} {r1[0]:.1f} {r1[1]:.1f}" '
            'fill="none" stroke="rgba(239,51,64,0.68)" stroke-width="3.2" stroke-dasharray="6 5" stroke-linecap="round"/>'
            f'<path d="M {r1[0]:.1f} {r1[1]:.1f} Q {(r1[0]+r2[0])/2:.1f} {(r1[1]+r2[1])/2:.1f} {r2[0]:.1f} {r2[1]:.1f}" '
            'fill="none" stroke="rgba(239,51,64,0.28)" stroke-width="2.0" stroke-dasharray="4 6" stroke-linecap="round"/>'
        )

    # Sort balls back-to-front by world rotated depth ry
    balls_sorted = sorted(
        ball_specs,
        key=lambda b: (b[0] - proj.cx) * proj.sin_y + (b[1] - proj.cy) * proj.cos_y,
    )
    balls_svg = "\n".join(_render_boccia_ball(proj, b[0], b[1], z_deck, b[2], b[3]) for b in balls_sorted)

    # Floating 3D Camera Pins (custom smart label sides per pin so ZERO overlaps ever!)
    pin_overrides: Dict[str, Dict[str, Any]] = poster.get("pin_layout", {})
    pins_svg = []

    for gm in cd.get("gopro_mounts", []):
        wx, wy = _map_norm_to_court(gm["x"], gm["y"])
        # Clamp G7 gracefully onto balcony ledge
        ov = pin_overrides.get(gm["id"], {})
        wx = ov.get("wx", wx)
        wy = ov.get("wy", wy)
        wz_floor = ov.get("z0", 2.05 if gm["id"] == "G7" else z_deck)
        wz_pin = ov.get("z", 3.15 if gm["id"] == "G7" else 1.55)
        side = ov.get("side", "left" if wx < 2.2 else "right")
        lbl = ov.get("label", gm["label"].replace(gm["id"], "").strip().split("/")[0].split()[:1][0])
        pins_svg.append(_render_floating_pin(proj, wx, wy, wz_floor, wz_pin, gm["id"], lbl, CRIMSON_HEX, "gopro", side, ov.get("yn", 0.0)))

    for ds in cd.get("dslr_stations", []):
        wx, wy = _map_norm_to_court(ds["x"], ds["y"])
        ov = pin_overrides.get(ds["id"], {})
        wx = ov.get("wx", wx)
        wy = ov.get("wy", wy)
        wz_floor = ov.get("z0", z_deck)
        wz_pin = ov.get("z", 1.75)
        side = ov.get("side", "left" if wx < 2.5 else "right")
        lbl = ov.get("label", "EYE-LVL" if ds["id"] == "D1" else "WIDE")
        pins_svg.append(_render_floating_pin(proj, wx, wy, wz_floor, wz_pin, ds["id"], lbl, GOLD_HEX, "dslr", side, ov.get("yn", 0.0)))

    # Floating iP17 Gimbal callout badge attached to primary gimbal path
    if cd.get("gimbal_paths"):
        gp0 = cd["gimbal_paths"][0]
        mid_pt = gp0["points"][len(gp0["points"]) // 2]
        wx, wy = _map_norm_to_court(mid_pt[0], mid_pt[1])
        ov_g = pin_overrides.get("iP17", {})
        wx = ov_g.get("wx", wx)
        wy = ov_g.get("wy", wy)
        pins_svg.append(
            _render_floating_pin(
                proj, wx, wy, z_deck + 0.14, ov_g.get("z", 1.55),
                "iP17", ov_g.get("label", "GIMBAL"), CYAN_HEX, "iphone",
                ov_g.get("side", "left" if wx < 3.0 else "right"), ov_g.get("yn", 0.0),
            )
        )

    # Assemble clean layered 3D SVG
    svg = f'''<svg viewBox="0 0 992 530" width="992" height="530" xmlns="http://www.w3.org/2000/svg" class="iso-court-svg">
  <defs>
    <linearGradient id="slab-front" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#1E3A6D"/>
      <stop offset="55%" stop-color="#13264A"/>
      <stop offset="100%" stop-color="#0B1830"/>
    </linearGradient>
    <linearGradient id="slab-left" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0D1C37"/>
      <stop offset="100%" stop-color="#071022"/>
    </linearGradient>
    <linearGradient id="slab-right" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#0E2040"/>
      <stop offset="100%" stop-color="#071124"/>
    </linearGradient>
    <linearGradient id="apron-top" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#152B52"/>
      <stop offset="100%" stop-color="#0B1932"/>
    </linearGradient>
    <linearGradient id="court-live" x1="0.1" y1="0" x2="0.9" y2="1">
      <stop offset="0%" stop-color="#2268D4"/>
      <stop offset="48%" stop-color="#154BA6"/>
      <stop offset="100%" stop-color="#0E3477"/>
    </linearGradient>
    <linearGradient id="court-vzone" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1A54B5"/>
      <stop offset="100%" stop-color="#103B85"/>
    </linearGradient>
    <linearGradient id="court-boxes" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#113878"/>
      <stop offset="100%" stop-color="#0B2554"/>
    </linearGradient>
    <linearGradient id="softbox-sheen" x1="0" y1="0" x2="0.85" y2="0.9">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.22"/>
      <stop offset="32%" stop-color="#BAE6FD" stop-opacity="0.06"/>
      <stop offset="60%" stop-color="#FFFFFF" stop-opacity="0"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.14"/>
    </linearGradient>
    <radialGradient id="ball-red" cx="34%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#FF7A83"/>
      <stop offset="38%" stop-color="#EF3340"/>
      <stop offset="82%" stop-color="#991B22"/>
      <stop offset="100%" stop-color="#5C0E14"/>
    </radialGradient>
    <radialGradient id="ball-blue" cx="34%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#7DD3FC"/>
      <stop offset="38%" stop-color="#2563EB"/>
      <stop offset="82%" stop-color="#1E3A8A"/>
      <stop offset="100%" stop-color="#0B1B4D"/>
    </radialGradient>
    <radialGradient id="ball-jack" cx="34%" cy="28%" r="72%">
      <stop offset="0%" stop-color="#FFFFFF"/>
      <stop offset="52%" stop-color="#E2E8F0"/>
      <stop offset="88%" stop-color="#94A3B8"/>
      <stop offset="100%" stop-color="#64748B"/>
    </radialGradient>
    <radialGradient id="puck-gloss" cx="32%" cy="24%" r="70%">
      <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.34"/>
      <stop offset="48%" stop-color="#FFFFFF" stop-opacity="0.04"/>
      <stop offset="100%" stop-color="#000000" stop-opacity="0.20"/>
    </radialGradient>
    <linearGradient id="ramp-metal" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#F8FAFC"/>
      <stop offset="45%" stop-color="#CBD5E1"/>
      <stop offset="100%" stop-color="#64748B"/>
    </linearGradient>
    <filter id="soft-blur-lg" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="20"/>
    </filter>
    <filter id="soft-blur-sm" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4.5"/>
    </filter>
    <filter id="soft-blur-xs" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="2.5"/>
    </filter>
    <marker id="cyan-arrow" viewBox="0 0 12 12" refX="7" refY="6" markerWidth="6.5" markerHeight="6.5" orient="auto">
      <path d="M1 1.5 L10 6 L1 10.5 L3.2 6 z" fill="#38BDF8"/>
    </marker>
  </defs>

  <!-- Floating Ground Cast Shadow -->
  <polygon points="{sh_pts}" fill="rgba(0,0,0,0.68)" filter="url(#soft-blur-lg)"/>

  <!-- Optional Behind-Court 3D Props (Balcony / Podium) -->
  {"".join(p for p in props_svg if "podium" in p or "balcony" in p)}

  <!-- Extruded 3D Apron Slab Walls -->
  <polygon points="{wall_left}" fill="url(#slab-left)" stroke="rgba(255,255,255,0.06)" stroke-width="0.9"/>
  <polygon points="{wall_right}" fill="url(#slab-right)" stroke="rgba(255,255,255,0.07)" stroke-width="0.9"/>
  <polygon points="{wall_front}" fill="url(#slab-front)" stroke="rgba(255,255,255,0.14)" stroke-width="1.1"/>
  <!-- Gold subtle keynote trim stripe along front slab edge -->
  <line x1="{proj.project(ax0, ay1, z_bot + 0.14)[0]:.1f}" y1="{proj.project(ax0, ay1, z_bot + 0.14)[1]:.1f}"
        x2="{proj.project(ax1, ay1, z_bot + 0.14)[0]:.1f}" y2="{proj.project(ax1, ay1, z_bot + 0.14)[1]:.1f}"
        stroke="#F5C85B" stroke-width="2.2" opacity="0.65"/>

  <!-- Apron Top Surface -->
  <polygon points="{apron_top}" fill="url(#apron-top)" stroke="rgba(255,255,255,0.20)" stroke-width="1.3"/>
  <polyline points="{rim_left}" fill="none" stroke="rgba(255,255,255,0.30)" stroke-width="1.4"/>
  <polyline points="{rim_front}" fill="none" stroke="rgba(255,255,255,0.42)" stroke-width="1.8"/>

  <!-- Raised 2nd-Tier Official Taraflex Deck -->
  <polygon points="{deck_left}" fill="#0D2552"/>
  <polygon points="{deck_right}" fill="#0E2B5F"/>
  <polygon points="{deck_front}" fill="#17448F"/>
  <polygon points="{live_poly}" fill="url(#court-live)"/>
  <polygon points="{v_poly}" fill="url(#court-vzone)"/>
  <polygon points="{box_poly}" fill="url(#court-boxes)"/>

  <!-- Tactile Floor Tile Micro-Grid -->
  {"".join(grid_lines)}

  <!-- Overhead Studio Softbox Specular Sheen -->
  <polygon points="{outer_line}" fill="url(#softbox-sheen)"/>

  <!-- Crisp Extruded White Court Markings -->
  <polygon points="{outer_line}" fill="none" stroke="rgba(248,250,252,0.94)" stroke-width="2.8" stroke-linejoin="round"/>
  <line x1="{tl_p1[0]:.1f}" y1="{tl_p1[1]:.1f}" x2="{tl_p2[0]:.1f}" y2="{tl_p2[1]:.1f}" stroke="rgba(248,250,252,0.95)" stroke-width="2.9"/>
  <polyline points="{v1[0]:.1f},{v1[1]:.1f} {v2[0]:.1f},{v2[1]:.1f} {v3[0]:.1f},{v3[1]:.1f}" fill="none" stroke="rgba(248,250,252,0.92)" stroke-width="2.5" stroke-linejoin="round"/>
  {"".join(box_divs)}

  <!-- Target Cross (+) -->
  <polygon points="{cross_sq}" fill="rgba(255,255,255,0.08)" stroke="rgba(248,250,252,0.90)" stroke-width="2.0"/>
  <line x1="{cx1[0]:.1f}" y1="{cx1[1]:.1f}" x2="{cx2[0]:.1f}" y2="{cx2[1]:.1f}" stroke="#FFFFFF" stroke-width="2.1"/>
  <line x1="{cy1[0]:.1f}" y1="{cy1[1]:.1f}" x2="{cy2[0]:.1f}" y2="{cy2[1]:.1f}" stroke="#FFFFFF" stroke-width="2.1"/>

  <!-- Floor Typography (Boxes 1-6 + Live Court label) -->
  {floor_lbl}
  {"".join(box_nums)}

  <!-- On-Court Props (Huddle Ring / VFX Plate / BC3 Ramp) -->
  {"".join(p for p in props_svg if "podium" not in p and "balcony" not in p)}

  <!-- Active Ball Roll Trail + Cyan Gimbal Ribbons -->
  {roll_trail}
  {"".join(gimbal_svg)}

  <!-- 3D Shaded Boccia Spheres (Painter Sorted) -->
  {balls_svg}

  <!-- Floating 3D Camera Pins & Stems -->
  {"".join(pins_svg)}
</svg>'''
    return svg


# ---------------------------------------------------------------------------
# HTML/CSS Poster Builder (Apple/Nike Keynote Aesthetic)
# ---------------------------------------------------------------------------
def _shot_tile_html(sh: Dict[str, Any]) -> str:
    gear = sh["gear"].upper()
    if gear == "GP":
        badge_cls, badge_lbl = "badge-gp", "GP"
    elif gear == "DSLR":
        badge_cls, badge_lbl = "badge-dslr", "DSLR"
    else:
        badge_cls, badge_lbl = "badge-ip", "iP17"
    spec = sh.get("spec", "")
    cue = sh.get("cue", sh.get("text", ""))
    return (
        f'<div class="shot-tile">'
        f'  <span class="gear-pill {badge_cls}">{esc(badge_lbl)}</span>'
        f'  <div class="shot-copy">'
        f'    <span class="shot-cue">{esc(cue)}</span>'
        f'    <span class="shot-spec">{esc(spec)}</span>'
        f'  </div>'
        f'</div>'
    )


def _reel_card_html(reel: Dict[str, Any], variant: str) -> str:
    code = reel["code"]
    title = reel.get("short_title", reel["title"])
    ref_short = reel.get("short_ref", reel["ref_file"].split("(")[0].strip()[:26])
    vfx_short = reel.get("short_vfx", reel["tough_vfx"][:64])
    shots = reel.get("short_shots", [
        {"gear": s["gear"], "spec": s["spec"].split()[0], "cue": " ".join(s["text"].split()[:5])}
        for s in reel["shots"][:4]
    ])
    grid_cls = "shot-grid-2x2" if len(shots) >= 4 else ("shot-grid-3" if len(shots) == 3 else "shot-grid-2")
    tiles = "\n".join(_shot_tile_html(s) for s in shots[:4])
    accent_cls = "reel-crimson" if variant == "crimson" else "reel-cyan"
    return f'''
    <section class="card reel-card {accent_cls}">
      <div class="reel-top">
        <div class="reel-title-group">
          <span class="reel-code">{esc(code)}</span>
          <h2 class="reel-title">{esc(title)}</h2>
        </div>
        <span class="ref-chip"><b>REF</b> · {esc(ref_short)}</span>
      </div>
      <div class="vfx-line">
        <span class="vfx-dot"></span>
        <span class="vfx-label">VFX</span>
        <span class="vfx-text">{esc(vfx_short)}</span>
      </div>
      <div class="shot-grid {grid_cls}">
        {tiles}
      </div>
    </section>'''


def build_html(day_data: Dict[str, Any], meta: Dict[str, Any]) -> str:
    poster = day_data.get("poster", {})
    logo_uri = get_logo_data_uri()
    logo_html = (
        f'<div class="crest-wrap"><img src="{logo_uri}" alt="Boccia India"/></div>'
        if logo_uri else '<div class="crest-wrap crest-fallback">BI</div>'
    )

    day_num = day_data["day"]
    wd_short = day_data["weekday"][:3]
    date_short = day_data["date_label"].replace(" 2027", "")
    hero_title = poster.get("hero_title", day_data["phase"])

    # 4-step minimal itinerary nodes
    itin = poster.get("itinerary_short", [
        {"time": s["time"], "label": " ".join(s["label"].split()[:2])}
        for s in day_data["itinerary_slots"][:4]
    ])
    itin_nodes = "\n".join(
        f'''<div class="tl-node">
              <div class="tl-dot-wrap"><span class="tl-dot"></span></div>
              <div class="tl-pill">
                <span class="tl-time">{esc(sl["time"])}</span>
                <span class="tl-label">{esc(sl["label"])}</span>
              </div>
            </div>'''
        for sl in itin[:4]
    )

    court_svg = build_isometric_court_svg(day_data)
    focus_short = poster.get("focus_short", day_data["court_diagram"]["focus_note"].removeprefix("Focus: ").strip()[:48])

    r1_html = _reel_card_html(day_data["reel_1"], "crimson")
    r2_html = _reel_card_html(day_data["reel_2"], "cyan")

    # DSLR Card
    dslr = day_data["dslr_posts"][0]
    dslr_title = poster.get("dslr_title", dslr["title"].replace("CAROUSEL: ", ""))
    dslr_tags = poster.get("dslr_tags", ["Wide Arena", "Eye-Level Focus", "Detail Macro"])
    dslr_spec = poster.get("dslr_spec", "1/1000s · f/2.8 · Eye-Level")
    tags_html = "\n".join(f'<span class="dslr-tag">{esc(t)}</span>' for t in dslr_tags[:3])

    folder_tag = f"Vizag_2027_Raw/Day_0{day_num}/"

    return f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<title>Vizag Day 0{day_num} Call-Sheet</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: {CANVAS_W}px;
    height: {CANVAS_H}px;
    overflow: hidden;
    background: {BG_HEX};
    color: {WHITE_HEX};
    font-family: -apple-system, BlinkMacSystemFont, "SF Pro Display", "SF Pro Text", "Helvetica Neue", Arial, sans-serif;
    -webkit-font-smoothing: antialiased;
  }}

  .poster {{
    position: relative;
    width: {CANVAS_W}px;
    height: {CANVAS_H}px;
    padding: 40px 44px 32px 44px;
    display: flex;
    flex-direction: column;
    gap: 20px;
    background:
      radial-gradient(ellipse 760px 400px at 50% 38%, rgba(30, 88, 185, 0.34) 0%, rgba(14, 34, 72, 0.14) 52%, rgba(9, 14, 26, 0) 78%),
      radial-gradient(circle 420px at 12% 8%, rgba(245, 200, 91, 0.08) 0%, rgba(9, 14, 26, 0) 68%),
      radial-gradient(circle 380px at 90% 82%, rgba(56, 189, 248, 0.07) 0%, rgba(9, 14, 26, 0) 70%),
      {BG_HEX};
  }}

  /* Top razor Indian tricolor hairline */
  .tricolor-bar {{
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 6px;
    display: flex;
  }}
  .tricolor-bar span:nth-child(1) {{ flex: 1; background: #FF9933; }}
  .tricolor-bar span:nth-child(2) {{ flex: 1; background: #F8FAFC; }}
  .tricolor-bar span:nth-child(3) {{ flex: 1; background: #138808; }}

  /* Subtle ambient grid dots behind poster */
  .poster::before {{
    content: "";
    position: absolute;
    inset: 0;
    background-image: radial-gradient(rgba(255,255,255,0.038) 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none;
    mask-image: linear-gradient(to bottom, rgba(0,0,0,0.45), rgba(0,0,0,0.08) 65%, transparent);
  }}

  /* ZONE 1: HERO HEADER */
  .header {{
    position: relative;
    z-index: 2;
    display: flex;
    align-items: center;
    gap: 24px;
    padding-top: 6px;
    height: 132px;
  }}
  .crest-wrap {{
    width: 102px;
    height: 102px;
    border-radius: 999px;
    background: #F8FAFC;
    border: 3px solid {GOLD_HEX};
    box-shadow: 0 12px 32px rgba(0,0,0,0.52), 0 0 0 6px rgba(245,200,91,0.12);
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
    overflow: hidden;
  }}
  .crest-wrap img {{
    width: 88px;
    height: 88px;
    object-fit: contain;
  }}
  .crest-fallback {{
    font-size: 36px; font-weight: 900; color: {BG_HEX};
  }}
  .header-body {{
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
    gap: 8px;
  }}
  .kicker-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
  }}
  .day-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(245, 200, 91, 0.14);
    border: 1.5px solid rgba(245, 200, 91, 0.72);
    color: {GOLD_HEX};
    font-size: 18px;
    font-weight: 800;
    letter-spacing: 1.4px;
  }}
  .venue-pill {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 16px;
    border-radius: 999px;
    background: {GOLD_HEX};
    color: #090E1A;
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 1.1px;
  }}
  .hero-title {{
    font-size: 62px;
    font-weight: 900;
    line-height: 0.98;
    letter-spacing: -1.8px;
    color: {WHITE_HEX};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .hero-sub {{
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.4px;
    color: #94A3B8;
  }}

  /* ZONE 2: MINIMAL 4-STEP ITINERARY STRIP */
  .timeline {{
    position: relative;
    z-index: 2;
    height: 102px;
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 14px;
    padding: 8px 4px 0 4px;
  }}
  .timeline-rail {{
    position: absolute;
    top: 20px;
    left: 60px;
    right: 60px;
    height: 2.5px;
    background: linear-gradient(90deg, rgba(245,200,91,0.35), {GOLD_HEX}, rgba(245,200,91,0.35));
    z-index: 0;
  }}
  .tl-node {{
    position: relative;
    z-index: 1;
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
  }}
  .tl-dot-wrap {{
    width: 24px;
    height: 24px;
    border-radius: 999px;
    background: rgba(245, 200, 91, 0.20);
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .tl-dot {{
    width: 11px;
    height: 11px;
    border-radius: 999px;
    background: {GOLD_HEX};
    box-shadow: 0 0 0 2.5px {BG_HEX};
  }}
  .tl-pill {{
    width: 100%;
    background: rgba(17, 24, 39, 0.92);
    border: 1px solid rgba(255, 255, 255, 0.10);
    border-radius: 16px;
    padding: 10px 12px;
    text-align: center;
    display: flex;
    flex-direction: column;
    gap: 2px;
  }}
  .tl-time {{
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 0.9px;
    color: {GOLD_HEX};
    font-variant-numeric: tabular-nums;
  }}
  .tl-label {{
    font-size: 19px;
    font-weight: 700;
    color: {WHITE_HEX};
    white-space: nowrap;
  }}

  /* ZONE 3: HERO 3D ISOMETRIC COURT SHOWPIECE */
  .court-zone {{
    position: relative;
    z-index: 2;
    height: 626px;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: space-between;
    padding-top: 2px;
  }}
  .court-stage-header {{
    width: 100%;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 4px;
  }}
  .court-eyebrow {{
    font-size: 16px;
    font-weight: 800;
    letter-spacing: 2.2px;
    color: #94A3B8;
    text-transform: uppercase;
  }}
  .focus-chip {{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 6px 16px;
    border-radius: 999px;
    background: rgba(245, 200, 91, 0.12);
    border: 1px solid rgba(245, 200, 91, 0.36);
    font-size: 16px;
    font-weight: 700;
    color: #FDE68A;
  }}
  .iso-court-svg {{
    display: block;
    width: 992px;
    height: 530px;
    overflow: visible;
  }}
  .legend-pill {{
    display: inline-flex;
    align-items: center;
    gap: 32px;
    padding: 11px 30px;
    border-radius: 999px;
    background: rgba(17, 24, 39, 0.90);
    border: 1px solid rgba(255, 255, 255, 0.11);
    font-size: 18px;
    font-weight: 700;
    color: #E2E8F0;
    box-shadow: 0 10px 26px rgba(0,0,0,0.38);
  }}
  .lg-item {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
  }}
  .lg-dot {{
    width: 13px;
    height: 13px;
    border-radius: 999px;
  }}

  /* ZONE 4: 3 ULTRA-CLEAN SHOOT CARDS */
  .cards-stack {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    gap: 18px;
    flex: 1;
  }}
  .card {{
    position: relative;
    background: {CARD_HEX};
    border: 1px solid rgba(255, 255, 255, 0.09);
    border-radius: 24px;
    overflow: hidden;
    box-shadow: 0 16px 38px rgba(0, 0, 0, 0.36);
  }}
  .reel-card {{
    padding: 24px 28px 24px 34px;
    display: flex;
    flex-direction: column;
    gap: 14px;
    min-height: 294px;
  }}
  .reel-card::before {{
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 7px;
  }}
  .reel-crimson::before {{ background: {CRIMSON_HEX}; }}
  .reel-cyan::before {{ background: {CYAN_HEX}; }}

  .reel-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 16px;
  }}
  .reel-title-group {{
    display: flex;
    align-items: center;
    gap: 16px;
    min-width: 0;
  }}
  .reel-code {{
    display: inline-flex;
    align-items: center;
    justify-content: center;
    height: 46px;
    padding: 0 16px;
    border-radius: 12px;
    font-size: 27px;
    font-weight: 900;
    letter-spacing: 0.6px;
    flex-shrink: 0;
  }}
  .reel-crimson .reel-code {{ background: {CRIMSON_HEX}; color: #FFFFFF; }}
  .reel-cyan .reel-code {{ background: {CYAN_HEX}; color: #090E1A; }}

  .reel-title {{
    font-size: 32px;
    font-weight: 900;
    letter-spacing: -0.7px;
    color: {WHITE_HEX};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .ref-chip {{
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 7px 14px;
    border-radius: 999px;
    background: rgba(255, 255, 255, 0.06);
    border: 1px solid rgba(255, 255, 255, 0.12);
    font-size: 16px;
    font-weight: 600;
    color: #CBD5E1;
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .ref-chip b {{
    font-weight: 900;
    letter-spacing: 0.8px;
  }}
  .reel-crimson .ref-chip b {{ color: #FCA5A5; }}
  .reel-cyan .ref-chip b {{ color: #7DD3FC; }}

  .vfx-line {{
    display: inline-flex;
    align-items: center;
    gap: 10px;
    padding: 8px 14px;
    border-radius: 11px;
    width: fit-content;
    max-width: 100%;
  }}
  .reel-crimson .vfx-line {{
    background: rgba(239, 51, 64, 0.11);
    border: 1px solid rgba(239, 51, 64, 0.28);
  }}
  .reel-cyan .vfx-line {{
    background: rgba(56, 189, 248, 0.11);
    border: 1px solid rgba(56, 189, 248, 0.28);
  }}
  .vfx-dot {{
    width: 8px; height: 8px; border-radius: 999px; flex-shrink: 0;
  }}
  .reel-crimson .vfx-dot {{ background: {CRIMSON_HEX}; }}
  .reel-cyan .vfx-dot {{ background: {CYAN_HEX}; }}
  .vfx-label {{
    font-size: 15px;
    font-weight: 900;
    letter-spacing: 1.4px;
  }}
  .reel-crimson .vfx-label {{ color: #FCA5A5; }}
  .reel-cyan .vfx-label {{ color: #7DD3FC; }}
  .vfx-text {{
    font-size: 19px;
    font-weight: 600;
    color: #F1F5F9;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}

  .shot-grid {{
    display: grid;
    gap: 12px;
    flex: 1;
  }}
  .shot-grid-2x2 {{ grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; }}
  .shot-grid-3 {{ grid-template-columns: 1fr 1fr; }}
  .shot-grid-3 .shot-tile:last-child {{ grid-column: 1 / -1; }}
  .shot-grid-2 {{ grid-template-columns: 1fr 1fr; }}

  .shot-tile {{
    background: #0B1221;
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 15px;
    padding: 13px 16px;
    display: flex;
    align-items: center;
    gap: 14px;
  }}
  .gear-pill {{
    min-width: 58px;
    height: 36px;
    border-radius: 10px;
    display: inline-flex;
    align-items: center;
    justify-content: center;
    font-size: 16px;
    font-weight: 900;
    letter-spacing: 0.4px;
    flex-shrink: 0;
  }}
  .badge-ip {{ background: {CYAN_HEX}; color: #090E1A; }}
  .badge-gp {{ background: {CRIMSON_HEX}; color: #FFFFFF; }}
  .badge-dslr {{ background: {GOLD_HEX}; color: #090E1A; }}

  .shot-copy {{
    display: flex;
    flex-direction: column;
    gap: 2px;
    min-width: 0;
  }}
  .shot-cue {{
    font-size: 22px;
    font-weight: 700;
    color: {WHITE_HEX};
    line-height: 1.15;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .shot-spec {{
    font-size: 15px;
    font-weight: 700;
    letter-spacing: 0.8px;
    color: #94A3B8;
  }}

  /* DSLR CARD */
  .dslr-card {{
    padding: 20px 28px 20px 34px;
    border-color: rgba(245, 200, 91, 0.30);
    display: flex;
    flex-direction: column;
    gap: 14px;
  }}
  .dslr-card::before {{
    content: "";
    position: absolute;
    left: 0; top: 0; bottom: 0;
    width: 7px;
    background: {GOLD_HEX};
  }}
  .dslr-top {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 14px;
  }}
  .dslr-title-row {{
    display: flex;
    align-items: center;
    gap: 14px;
    min-width: 0;
  }}
  .dslr-icon {{
    width: 44px;
    height: 44px;
    border-radius: 12px;
    background: {GOLD_HEX};
    display: flex;
    align-items: center;
    justify-content: center;
    flex-shrink: 0;
  }}
  .dslr-title {{
    font-size: 27px;
    font-weight: 900;
    letter-spacing: -0.5px;
    color: {WHITE_HEX};
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .dslr-spec-pill {{
    padding: 7px 15px;
    border-radius: 999px;
    background: rgba(245, 200, 91, 0.14);
    border: 1px solid rgba(245, 200, 91, 0.48);
    font-size: 16px;
    font-weight: 800;
    color: {GOLD_HEX};
    white-space: nowrap;
    flex-shrink: 0;
  }}
  .dslr-tags {{
    display: flex;
    gap: 12px;
  }}
  .dslr-tag {{
    flex: 1;
    text-align: center;
    padding: 11px 16px;
    border-radius: 12px;
    background: #0B1221;
    border: 1px solid rgba(245, 200, 91, 0.22);
    font-size: 19px;
    font-weight: 700;
    color: #FDE68A;
    white-space: nowrap;
  }}

  /* ZONE 5: CLEAN 1-LINE FOOTER */
  .footer-wrap {{
    position: relative;
    z-index: 2;
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: 10px;
    margin-top: 2px;
  }}
  .footer-pill {{
    width: 100%;
    padding: 16px 26px;
    border-radius: 999px;
    background: rgba(17, 24, 39, 0.92);
    border: 1px solid rgba(56, 189, 248, 0.32);
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 14px;
    font-size: 20px;
    font-weight: 700;
    color: #E2E8F0;
    box-shadow: 0 12px 28px rgba(0,0,0,0.40);
  }}
  .footer-kicker {{
    color: {GOLD_HEX};
    font-weight: 900;
    letter-spacing: 1.2px;
  }}
  .footer-path {{
    color: {CYAN_HEX};
    font-weight: 800;
  }}
  .footer-meta {{
    font-size: 15px;
    font-weight: 600;
    letter-spacing: 1.1px;
    color: #64748B;
    text-transform: uppercase;
  }}
</style>
</head>
<body>
  <div class="poster">
    <div class="tricolor-bar"><span></span><span></span><span></span></div>

    <!-- ZONE 1: HERO HEADER -->
    <header class="header">
      {logo_html}
      <div class="header-body">
        <div class="kicker-row">
          <span class="day-pill">DAY 0{day_num} · {esc(wd_short)} · {esc(date_short)}</span>
          <span class="venue-pill">AMTZ CAMPUS | VIZAG</span>
        </div>
        <h1 class="hero-title">{esc(hero_title)}</h1>
        <p class="hero-sub">11th National Boccia Championships 2027 · Daily Shoot Call-Sheet</p>
      </div>
    </header>

    <!-- ZONE 2: MINIMAL 4-STEP ITINERARY -->
    <section class="timeline">
      <div class="timeline-rail"></div>
      {itin_nodes}
    </section>

    <!-- ZONE 3: HERO 3D ISOMETRIC COURT -->
    <section class="court-zone">
      <div class="court-stage-header">
        <span class="court-eyebrow">3D Court Camera Rig Map</span>
        <span class="focus-chip">✦ {esc(focus_short)}</span>
      </div>
      {court_svg}
      <div class="legend-pill">
        <span class="lg-item"><span class="lg-dot" style="background:{CRIMSON_HEX};"></span>GoPro Fixed</span>
        <span class="lg-item"><span class="lg-dot" style="background:{CYAN_HEX};"></span>iPhone 17 + Gimbal</span>
        <span class="lg-item"><span class="lg-dot" style="background:{GOLD_HEX};"></span>DSLR Eye-Level</span>
      </div>
    </section>

    <!-- ZONE 4: 3 ULTRA-CLEAN VISUAL SHOOT CARDS -->
    <main class="cards-stack">
      {r1_html}
      {r2_html}
      <section class="card dslr-card">
        <div class="dslr-top">
          <div class="dslr-title-row">
            <span class="dslr-icon">
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none">
                <path d="M8.2 4h7.6l1.7 2.5H20a2.2 2.2 0 0 1 2.2 2.2v9.1A2.2 2.2 0 0 1 20 20H4a2.2 2.2 0 0 1-2.2-2.2V8.7A2.2 2.2 0 0 1 4 6.5h2.5L8.2 4z" fill="#090E1A"/>
                <circle cx="12" cy="13" r="4.1" fill="#F5C85B"/>
                <circle cx="12" cy="13" r="2.2" fill="#090E1A"/>
              </svg>
            </span>
            <h2 class="dslr-title">{esc(dslr_title)}</h2>
          </div>
          <span class="dslr-spec-pill">{esc(dslr_spec)}</span>
        </div>
        <div class="dslr-tags">
          {tags_html}
        </div>
      </section>
    </main>

    <!-- ZONE 5: CLEAN 1-LINE FOOTER -->
    <footer class="footer-wrap">
      <div class="footer-pill">
        <span class="footer-kicker">● TONIGHT:</span>
        <span>iPhone → <b class="footer-path">Drive</b></span>
        <span style="color:#475569;">|</span>
        <span>GoPro &amp; DSLR → <b class="footer-path">Laptop</b></span>
        <span style="color:#475569;">|</span>
        <span style="color:#F8FAFC;font-weight:800;">Day_0{day_num}</span>
      </div>
      <div class="footer-meta">bocciaindia.com · @boccia_india · Flash Off · Seated Eye-Level 1.1m</div>
    </footer>
  </div>
</body>
</html>'''


# ---------------------------------------------------------------------------
# Headless Chrome Renderer (@2x Retina = 2160x3840) + Clean Pillow Fallback
# ---------------------------------------------------------------------------
def _render_with_chrome(chrome_bin: str, html_str: str, out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="boccia_callsheet_") as td:
        html_file = Path(td) / "poster.html"
        html_file.write_text(html_str, encoding="utf-8")
        cmd = [
            chrome_bin,
            "--headless=new",
            "--disable-gpu-sandbox",
            "--no-sandbox",
            "--disable-dev-shm-usage",
            "--hide-scrollbars",
            f"--window-size={CANVAS_W},{CANVAS_H}",
            "--force-device-scale-factor=2",
            "--default-background-color=090e1aff",
            f"--screenshot={out_path}",
            f"file://{html_file}",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, timeout=60)
        if res.returncode != 0 or not out_path.exists():
            raise RuntimeError(f"Chrome screenshot failed (code {res.returncode}): {res.stderr.strip()}")


def _render_pillow_fallback(day_data: Dict[str, Any], meta: Dict[str, Any], out_path: Path) -> None:
    """Clean minimalist fallback if Chrome is not installed on a future machine."""
    from PIL import Image, ImageDraw, ImageFont

    def clean(s: str) -> str:
        assert_no_banned_venue(s)
        return s.replace("·", "|").replace("•", "-").replace("→", "->")

    img = Image.new("RGB", (CANVAS_W, CANVAS_H), (9, 14, 26))
    d = ImageDraw.Draw(img)
    font_b = ImageFont.load_default()
    try:
        font_h = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 52, index=1)
        font_t = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 28, index=1)
        font_b = ImageFont.truetype("/System/Library/Fonts/HelveticaNeue.ttc", 22, index=0)
    except Exception:
        font_h = font_t = font_b

    poster = day_data.get("poster", {})
    d.text((54, 60), clean(f"DAY 0{day_data['day']} | {day_data['date_label']} | AMTZ CAMPUS | VIZAG"), font=font_t, fill=(245, 200, 91))
    d.text((54, 110), clean(poster.get("hero_title", day_data["phase"])), font=font_h, fill=(248, 250, 252))
    y = 240
    for sl in poster.get("itinerary_short", day_data["itinerary_slots"][:4]):
        d.text((54, y), clean(f"{sl['time']}  -  {sl['label']}"), font=font_t, fill=(226, 232, 240))
        y += 48
    y += 60
    for r, col in [(day_data["reel_1"], (239, 51, 64)), (day_data["reel_2"], (56, 189, 248))]:
        d.rounded_rectangle([48, y, CANVAS_W - 48, y + 360], radius=24, fill=(17, 24, 39), outline=col, width=3)
        d.text((80, y + 28), clean(f"{r['code']}  {r.get('short_title', r['title'])}"), font=font_t, fill=col)
        sy = y + 90
        for sh in r.get("short_shots", r["shots"][:4]):
            d.text((80, sy), clean(f"[{sh['gear']}]  {sh.get('cue', sh.get('text', ''))}  ({sh['spec']})"), font=font_b, fill=(248, 250, 252))
            sy += 54
        y += 410
    d.text((54, CANVAS_H - 90), clean(f"TONIGHT: Drop clips -> Vizag_2027_Raw/Day_0{day_data['day']}/"), font=font_t, fill=(56, 189, 248))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path, "PNG", optimize=True)


def render_day_infographic(day_num: int, out_path: Path, data_path: Path = DEFAULT_DATA) -> Path:
    with open(data_path, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    day_data = next((d for d in data["days"] if d["day"] == day_num), None)
    if not day_data:
        raise ValueError(f"Day {day_num} not found in {data_path}")

    chrome_bin = find_chrome()
    if chrome_bin:
        html_str = build_html(day_data, data)
        _render_with_chrome(chrome_bin, html_str, out_path)
    else:
        print("[WARN] Google Chrome not found — using clean Pillow fallback.")
        _render_pillow_fallback(day_data, data, out_path)
    return out_path


def main():
    parser = argparse.ArgumentParser(description="Generate Vizag 2027 3D Isometric Morning Call-Sheet Poster PNG.")
    parser.add_argument("--day", type=int, help="Day number (1-8)")
    parser.add_argument("--out", type=str, help="Output PNG path (for --day)")
    parser.add_argument("--all", action="store_true", help="Render all 8 days")
    parser.add_argument("--out-dir", type=str, help="Output folder (for --all)")
    parser.add_argument("--data", type=str, default=str(DEFAULT_DATA), help="Path to vizag_8day_plans.json")
    args = parser.parse_args()

    data_p = Path(args.data)
    if args.all:
        if not args.out_dir:
            parser.error("--out-dir is required with --all")
        out_dir = Path(args.out_dir)
        for d in range(1, 9):
            p = out_dir / f"Day0{d}_Morning_CallSheet_Infographic.png"
            render_day_infographic(d, p, data_p)
            print(f"[OK] Day {d} -> {p} ({p.stat().st_size // 1024} KB)")
    else:
        if not args.day or not args.out:
            parser.error("--day and --out are required (or use --all --out-dir)")
        p = render_day_infographic(args.day, Path(args.out), data_p)
        print(f"[OK] Day {args.day} -> {p} ({p.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
