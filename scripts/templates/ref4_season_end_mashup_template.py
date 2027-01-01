#!/usr/bin/env python3
"""
ref4_season_end_mashup_template.py — Sanitized Portable Template
Archetype: Ref 4 (DhFwwFyxM5D) Bleed-Free Clean VO + Real 0:00 Song Intro Mashup
           + Vivid Sculpted Physical SFX (-4 to -8 dB rel music) + 2-Pass -14.0 LUFS Master.

Imports reusable generators straight from ../sfx_dsp_toolkit.py!
Zero hardcoded secrets or user-specific paths; uses BOCCIA_WORKSPACE env var (or --root).
"""

import argparse
import os
import sys
from pathlib import Path
import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as sig

SCRIPTS_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS_DIR))
import sfx_dsp_toolkit as sfx_lib

SR = 48000
FPS = 30
TOTAL_FRAMES = 825          # 27.500s exact @ 30fps
DUR = TOTAL_FRAMES / FPS
N = int(round(SR * DUR))

# Exact 17E Mashup Anchor Grid (Djo - End of Beginning + Clean VO c3vaS82XZSo)
VO_SHIFT = 0.050
VO_CUT_SRC = 6.045
INTRO_REEL_START = 0.350    # Beat 1 kick (9 x 0.750s beats before DROP_REEL=7.100s!)
BRIDGE_REEL = 4.100         # On-beat D-major -> B-minor relative minor bridge (s=33.107s)
DROP_REEL = 7.100           # f=213 Chorus 1 D-major Drop (s=36.107s)


def load_wav_f64(path):
    sr, d = wav.read(str(path))
    if d.dtype == np.int16:
        d = d.astype(np.float64) / 32768.0
    elif d.dtype == np.int32:
        d = d.astype(np.float64) / 2147483648.0
    else:
        d = d.astype(np.float64)
    if d.ndim == 1:
        d = np.stack([d, d], axis=1)
    if sr != SR:
        g = np.gcd(sr, SR)
        d = sig.resample_poly(d, SR // g, sr // g, axis=0)
    return d - np.mean(d, axis=0, keepdims=True)


def build_vo_stem(vo_path):
    """HPF 85Hz + broadcast commentator compression + 3.2kHz presence lift -> -13.8 dBFS active RMS."""
    vo_src = load_wav_f64(vo_path)
    out = np.zeros((N, 2), dtype=np.float64)
    seg = vo_src[:min(len(vo_src), int(round(VO_CUT_SRC * SR)))].copy()
    seg = sig.sosfiltfilt(sig.butter(2, 85.0, btype="highpass", fs=SR, output="sos"), seg, axis=0)
    fi, fo = int(0.050 * SR), int(0.045 * SR)
    seg[:fi] *= (np.sin(np.linspace(0, np.pi / 2, fi)) ** 1.5)[:, None]
    seg[-fo:] *= (np.cos(np.linspace(0, np.pi / 2, fo)) ** 1.6)[:, None]

    env = np.abs(seg).max(axis=1)
    b_s, a_s = sig.butter(1, 22.0, fs=SR)
    env_sm = np.maximum(1e-9, sig.lfilter(b_s, a_s, env))
    thr = sfx_lib.db2lin(-22.0)
    seg *= np.where(env_sm > thr, (env_sm / thr) ** (-0.58), 1.0)[:, None]
    b_pk, a_pk = sig.iirpeak(3200.0, Q=1.4, fs=SR)
    seg = seg + 0.34 * sig.lfilter(b_pk, a_pk, seg, axis=0)

    active = np.sqrt(np.mean(seg ** 2, axis=1))
    cur_rms = np.sqrt(np.mean(seg[active > sfx_lib.db2lin(-40.0)] ** 2) + 1e-12)
    seg *= sfx_lib.db2lin(-13.8) / cur_rms

    pos = int(round(VO_SHIFT * SR))
    end = min(N, pos + len(seg))
    out[pos:end] = seg[:end - pos]
    return out


def build_ref4_sfx_stem(seed=172027):
    """Exact signature Ref-4 physical SFX cue sheet (tucked -4 to -8 dB rel music!)."""
    rng = np.random.default_rng(seed)
    sfx = np.zeros((N, 2), dtype=np.float64)

    # 1. Opener word pops (and / with / that / The / season)
    for fi, pan, pitch, g in [(13, -0.35, 1140, -7.8), (27, -0.18, 1300, -7.0), (41, -0.05, 1180, -7.2), (52, 0.0, 1020, -8.5), (84, 0.08, 1360, -7.2)]:
        sfx_lib.place_stereo(sfx, sfx_lib.make_typewriter_pop(0.028, pitch, 0.44, pan, SR, rng), fi / FPS, g, SR)

    # 2. Split-flap odometer ratchet + heavy lock latch on '2026' (f=81)
    for idx, fi in enumerate([58, 60, 62, 64, 66, 68, 70, 72, 75, 78]):
        sfx_lib.place_stereo(sfx, sfx_lib.make_odometer_tick(960.0 + idx * 78.0, -0.12 + idx * 0.025, SR, rng), fi / FPS, -10.0 + idx * 0.30, SR)
    sfx_lib.place_stereo(sfx, sfx_lib.make_shutter_slam(0.085, 195.0, 1750.0, 0.0, SR, rng), 81 / FPS, -5.5, SR)

    # 3. Stereo triptych slams (L / C / R)
    for fi, pan, phz, chz in [(120, -0.60, 132.0, 1580.0), (131, 0.0, 148.0, 1820.0), (140, 0.60, 165.0, 2060.0)]:
        sfx_lib.place_stereo(sfx, sfx_lib.make_shutter_slam(0.095, phz, chz, pan, SR, rng), fi / FPS, -4.8, SR)

    # 4. All 6 xenon camera-flash chk-POP! cues on 2f #F0EEE1 flashes
    for fi, g in [(156, -5.2), (183, -4.5), (264, -5.4), (491, -3.8), (608, -5.2), (639, -5.4)]:
        sfx_lib.place_stereo(sfx, sfx_lib.make_camera_flash_chkpop(0.16, SR, rng), fi / FPS, g, SR)

    # 5. 'Good night.' sub-drop + staircase ticks + high-velocity tape zip-whip into Chorus 1 Drop (f=213)
    sfx_lib.place_stereo(sfx, sfx_lib.make_sub_drop(0.95, 110.0, 31.0, 0.40, SR, rng), 183 / FPS, -4.2, SR)
    sfx_lib.place_stereo(sfx, sfx_lib.make_tape_zip_whip(0.32, SR, rng), 206.0 / FPS, -3.8, SR)
    sfx_lib.place_stereo(sfx, sfx_lib.make_sub_drop(0.55, 96.0, 34.0, 0.45, SR, rng), 212.8 / FPS, -4.4, SR)

    # 6. Expanding 16:9 shutter (6 DSLR clicks) + SIGNATURE 1760->5250 Hz capacitor charge whine -> flash!
    for i, fi in enumerate([360, 382, 404, 426, 448, 470]):
        sfx_lib.place_stereo(sfx, sfx_lib.make_dslr_shutter(0.042, 1600.0 + i * 110.0, -0.28 + 0.11 * i, SR, rng), fi / FPS, -5.0, SR)
    sfx_lib.place_stereo(sfx, sfx_lib.make_capacitor_whine(2.84, 1760.0, 5250.0, SR, rng), 405.5 / FPS, -7.2, SR)

    # 7. Split-wipe whoosh into billowing Indian Flag
    sfx_lib.place_stereo(sfx, sfx_lib.make_air_whoosh(0.42, 190.0, 2200.0, -0.82, 0.82, 0.44, SR, rng), 690.0 / FPS, -4.6, SR)

    # 8. Ballistic aerial firework whistles + mortar booms & stereo crackles
    for fi, pan in [(744.5, 0.0), (747.5, -0.55), (750.0, 0.55)]:
        sfx_lib.place_stereo(sfx, sfx_lib.make_firework_whistle(0.28, pan, SR, rng), fi / FPS, -6.5, SR)
    for fi, pan, sz, g in [(753, 0.0, 1.15, -3.6), (755, -0.60, 0.92, -5.8), (757, 0.60, 0.95, -5.6), (768, -0.37, 0.72, -7.2), (772, 0.40, 0.74, -7.0)]:
        sfx_lib.place_stereo(sfx, sfx_lib.make_firework_burst(1.55, sz, pan, SR, rng), fi / FPS, g, SR)

    return sfx


def main():
    parser = argparse.ArgumentParser(description="Ref 4 17E Clean-VO Mashup & Sculpted SFX Audio Builder")
    parser.add_argument("--vo", type=Path, help="Path to 01_clean_vo_c3vaS82XZSo.wav")
    parser.add_argument("--song", type=Path, help="Path to 02_djo_end_of_beginning.wav")
    parser.add_argument("--out", type=Path, default=Path("master_audio_17E.wav"))
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    sfx_stem = build_ref4_sfx_stem()
    if args.dry_run or not args.vo or not args.song:
        print(f"Ref4 17E SFX stem synthesized OK: shape={sfx_stem.shape}, peak={20*np.log10(np.max(np.abs(sfx_stem))+1e-12):.2f} dBFS")
        print("Pass --vo <clean_vo.wav> --song <djo.wav> --out <master.wav> to build & 2-pass loudnorm master.")
        return

    vo_stem = build_vo_stem(args.vo)
    song = load_wav_f64(args.song)
    bed = np.zeros((N, 2), dtype=np.float64)

    xf = int(round(0.065 * SR))
    s0 = int(round(0.100 * SR))
    n_intro = int(round((BRIDGE_REEL - INTRO_REEL_START) * SR)) + xf
    intro = song[s0:s0 + n_intro].copy()
    intro[-xf:] *= (np.cos(np.linspace(0, np.pi / 2, xf)))[:, None]
    t_i = np.arange(len(intro)) / SR + INTRO_REEL_START
    intro *= sfx_lib.db2lin(np.interp(t_i, [0.35, 0.48, 3.30, 3.55, 3.92, 4.10], [-3.5, -5.2, -5.0, -2.5, -3.5, -4.5]))[:, None]
    r0_i = int(round(INTRO_REEL_START * SR))
    bed[r0_i:r0_i + len(intro)] += intro

    r_pre = int(round(BRIDGE_REEL * SR))
    s_pre = int(round(33.107 * SR))
    main_seg = song[s_pre:s_pre + (N - r_pre)].copy()
    main_seg[:xf] *= (np.sin(np.linspace(0, np.pi / 2, xf)))[:, None]
    t_m = np.arange(len(main_seg)) / SR + BRIDGE_REEL
    main_seg *= sfx_lib.db2lin(np.interp(t_m, [4.10, 4.90, 5.15, 5.52, 5.64, 6.02, 6.18, 6.32, DUR], [-5.2, -5.2, -3.2, -3.8, -9.2, -9.2, -1.8, 0.0, 0.0]))[:, None]
    n_out = int(round(1.45 * SR))
    main_seg[-n_out:] *= (np.cos(np.linspace(0, np.pi / 2, n_out)) ** 1.85)[:, None]
    bed[r_pre:r_pre + len(main_seg)] += main_seg

    mix = bed + vo_stem + sfx_stem
    pk = float(np.max(np.abs(mix)))
    if pk > 0.94:
        mix = np.tanh(mix / pk * 1.12) / np.tanh(1.12) * 0.94
    raw_tmp = args.out.with_name(args.out.stem + "_raw.wav")
    wav.write(str(raw_tmp), SR, mix.astype(np.float32))
    summary = sfx_lib.master_loudnorm(raw_tmp, args.out, target_i=-14.0, target_tp=-1.9, limiter_db=-1.7, sr=SR, duration_sec=DUR)
    print(summary)


if __name__ == "__main__":
    main()
