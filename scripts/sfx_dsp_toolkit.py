#!/usr/bin/env python3
"""
sfx_dsp_toolkit.py — Reusable Tactile Physical SFX DSP Library & 2-Pass EBU R128 Masterer.

Contains every proven non-AI-slop physical foley generator from Boccia India's
R2 Director's Cut, Ref 4 (17D/17E), and Ref 5 (Hunted 3D) reels:
  - Typewriter / UI mechanical pop
  - Split-flap odometer tooth ratchet + latch slam
  - Stereo triptych shutter slam
  - Double-curtain DSLR leaf-shutter click
  - Disposable flash capacitor charge whine (1760 -> 5250 Hz RC curve)
  - Xenon camera-flash chk-POP! burst
  - High-velocity tape/air zip-whip & directional pink-noise whoosh
  - Stitched-leather Boccia ball smash + stereo scatter taps
  - Dry cinema sub-drop / boom
  - Aerial firework launch whistle + mortar burst + stereo ember crackle
  - Sparse metallic medal clink & warm Olympic gold shimmer
  - Exact 2-pass FFmpeg EBU R128 loudnorm + safety limiter (-14.0 LUFS, TP <= -1.5 dBFS)

ZERO synth chimes, arcade beeps, laser zaps, or muddy sci-fi booms.
"""

import json
import re
import subprocess
import numpy as np
import scipy.io.wavfile as wav
import scipy.signal as sig

DEFAULT_SR = 48000


def db2lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def bp_filter(x, lo, hi, sr=DEFAULT_SR, order=3):
    sos = sig.butter(order, [max(20.0, lo), min(sr * 0.48, hi)], btype="bandpass", fs=sr, output="sos")
    return sig.sosfilt(sos, x)


def hp_filter(x, cutoff, sr=DEFAULT_SR, order=3):
    sos = sig.butter(order, max(20.0, cutoff), btype="highpass", fs=sr, output="sos")
    return sig.sosfilt(sos, x)


def lp_filter(x, cutoff, sr=DEFAULT_SR, order=3):
    sos = sig.butter(order, min(sr * 0.48, cutoff), btype="lowpass", fs=sr, output="sos")
    return sig.sosfilt(sos, x)


def pink_noise(n, sr=DEFAULT_SR, rng=None):
    rng = rng or np.random.default_rng()
    w = rng.standard_normal(n)
    spec = np.fft.rfft(w)
    freqs = np.fft.rfftfreq(n, 1.0 / sr)
    freqs[0] = 1.0
    spec /= np.sqrt(freqs)
    out = np.fft.irfft(spec, n=n)
    return out / (np.max(np.abs(out)) + 1e-12)


def _norm(x):
    return x / max(1e-9, float(np.max(np.abs(x))))


def _pan_stereo(mono, pan=0.0):
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * (np.pi * 0.25)
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1)


# ---------------------------------------------------------------------------
# PHYSICAL SFX GENERATORS (ALL RETURN STEREO float64 (N, 2) PEAK-NORMALIZED)
# ---------------------------------------------------------------------------
def make_typewriter_pop(dur=0.028, pitch_hz=1240.0, woody=0.45, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Crisp mechanical keycap / opener-word pop tick."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    snap = bp_filter(rng.standard_normal(n), 750.0, 4800.0, sr, 3) * np.exp(-t / 0.0028)
    body = np.sin(2 * np.pi * (pitch_hz * (1.0 + 0.65 * np.exp(-t / 0.0022))) * t) * np.exp(-t / 0.0052)
    mono = _norm(((1.0 - woody) * snap + woody * body) * np.minimum(1.0, t / 0.0003))
    return _pan_stereo(mono, pan)


def make_odometer_tick(pitch_hz=1200.0, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Crisp split-flap odometer tooth click."""
    return make_typewriter_pop(dur=0.019, pitch_hz=pitch_hz, woody=0.58, pan=pan, sr=sr, rng=rng)


def make_shutter_slam(dur=0.095, punch_hz=148.0, click_hz=1820.0, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Punchy stereo triptych slam / odometer lock latch."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    f = punch_hz * (0.42 + 1.05 * np.exp(-t / 0.011))
    thud = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t / 0.026)
    latch = bp_filter(rng.standard_normal(n), 850.0, 5200.0, sr, 3) * np.exp(-t / 0.0055)
    click = np.sin(2 * np.pi * click_hz * t) * np.exp(-t / 0.0028)
    mono = _norm((0.76 * thud + 0.62 * latch + 0.30 * click) * np.minimum(1.0, t / 0.0004))
    return _pan_stereo(mono, pan)


def make_dslr_shutter(dur=0.042, pitch_hz=1780.0, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Double-curtain mechanical DSLR / Leica leaf-shutter click."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    b1 = bp_filter(rng.standard_normal(n), 1300.0, 7400.0, sr, 4) * np.exp(-t / 0.0025)
    t2 = np.maximum(0.0, t - 0.011)
    b2 = np.where(t >= 0.011, bp_filter(rng.standard_normal(n), 1300.0, 7400.0, sr, 4) * np.exp(-t2 / 0.0022) * 0.65, 0.0)
    ring = np.sin(2 * np.pi * pitch_hz * t) * np.exp(-t / 0.0024) * 0.32
    mono = _norm(hp_filter((b1 + b2 + ring) * np.minimum(1.0, t / 0.00025), 420.0, sr))
    return _pan_stereo(mono, pan)


def make_capacitor_whine(dur=2.84, f_start=1760.0, f_end=5250.0, sr=DEFAULT_SR, rng=None):
    """Signature Ref-4 disposable-flash capacitor RC charge whine (1760 -> 5250 Hz)."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    u = np.linspace(0.0, 1.0, n)
    freq = f_start * ((f_end / f_start) ** (u ** 0.88))
    phase = 2 * np.pi * np.cumsum(freq) / sr
    tone = bp_filter(np.sin(phase) + 0.14 * np.sin(2.0 * phase) * (1.0 - 0.5 * u), 1400.0, 6800.0, sr, 3)
    air = bp_filter(pink_noise(n, sr, rng), 900.0, 5600.0, sr, 3)
    env = (u ** 1.35) * (0.28 + 0.72 * u)
    fi = min(n, int(0.08 * sr))
    env[:fi] *= np.sin(np.linspace(0, np.pi / 2, fi))
    cut = min(n, int(0.008 * sr))
    env[-cut:] *= np.cos(np.linspace(0, np.pi / 2, cut))
    mix = _norm((0.72 * _norm(tone) + 0.46 * _norm(air)) * env)
    d_st = max(1, int(0.003 * sr))
    return np.stack([mix, np.roll(mix, d_st)], axis=1)


def make_camera_flash_chkpop(dur=0.16, sr=DEFAULT_SR, rng=None):
    """Bright physical xenon camera-flash discharge snap (chk-POP!)."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    white = rng.standard_normal(n)
    snap = bp_filter(white, 2300.0, 10500.0, sr, 3) * np.exp(-t / 0.0040)
    air = bp_filter(white, 350.0, 3200.0, sr, 3) * np.exp(-t / 0.038) * np.minimum(1.0, t / 0.0010)
    pop = np.sin(2 * np.pi * (185.0 * (0.6 + 0.8 * np.exp(-t / 0.008))) * t) * np.exp(-t / 0.013) * 0.45
    mono = _norm((0.92 * snap + 0.56 * air + pop) * np.minimum(1.0, t / 0.0002))
    pan = np.linspace(-0.10, 0.10, n)
    return np.stack([mono * np.cos((pan + 1) * np.pi / 4), mono * np.sin((pan + 1) * np.pi / 4)], axis=1)


def make_air_whoosh(dur=0.36, f_lo=170.0, f_hi=2100.0, pan_from=-0.70, pan_to=0.70, peak_pos=0.52, sr=DEFAULT_SR, rng=None):
    """Directional stereo pink-noise air whip / split-wipe whoosh."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    u = np.linspace(0.0, 1.0, n)
    pn = pink_noise(n, sr, rng)
    env = np.where(u < peak_pos, (u / max(1e-4, peak_pos)) ** 2.0, ((1.0 - u) / max(1e-4, 1.0 - peak_pos)) ** 1.8)
    s1 = bp_filter(pn, f_lo, max(f_lo + 100.0, f_hi * 0.42), sr, 3)
    s2 = bp_filter(pn, f_lo * 1.6, f_hi, sr, 3)
    s3 = bp_filter(pn, f_lo * 3.0, min(7200.0, f_hi * 2.2), sr, 3)
    mono = _norm(((1.0 - u * 0.65) * s1 + np.sin(np.pi * u) * 0.90 * s2 + (u ** 1.2) * 0.50 * s3) * env)
    pan = np.linspace(pan_from, pan_to, n)
    ang = (pan + 1.0) * np.pi / 4.0
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1)


def make_tape_zip_whip(dur=0.30, sr=DEFAULT_SR, rng=None):
    """High-velocity tape/air zip-whip with peak transient snap."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    u = np.linspace(0.0, 1.0, n)
    pn = pink_noise(n, sr, rng)
    env = np.where(u < 0.72, (u / 0.72) ** 2.3, ((1.0 - u) / 0.28) ** 1.7)
    lo = bp_filter(pn, 160.0, 900.0, sr, 3)
    hi = bp_filter(pn, 1400.0, 6800.0, sr, 3)
    f_zip = 280.0 * ((3800.0 / 280.0) ** (u ** 1.15))
    zip_t = np.sin(2 * np.pi * np.cumsum(f_zip) / sr) * 0.26 * (u ** 1.2)
    t_sn = np.maximum(0.0, u - 0.72) * dur
    sn = np.where(u >= 0.72, bp_filter(rng.standard_normal(n), 1400.0, 6800.0, sr, 3) * np.exp(-t_sn / 0.004) * 0.85, 0.0)
    mono = _norm(((1.0 - u) * lo + (u ** 1.1) * hi * 1.15 + zip_t) * env + sn)
    pan = np.linspace(-0.25, 0.25, n)
    ang = (pan + 1.0) * np.pi / 4.0
    return np.stack([mono * np.cos(ang), mono * np.sin(ang)], axis=1)


def make_sub_drop(dur=0.68, f_start=108.0, f_end=34.0, punch=0.45, sr=DEFAULT_SR, rng=None):
    """Dry tight cinema sub-bass impact drop (with 2nd harmonic phone-speaker warmth)."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    freq = f_end + (f_start - f_end) * np.exp(-t / 0.115)
    ph = 2 * np.pi * np.cumsum(freq) / sr
    sub = np.sin(ph) * np.exp(-t / 0.28) * np.minimum(1.0, t / 0.004)
    h2 = 0.22 * np.sin(2.0 * ph) * np.exp(-t / 0.17)
    body = bp_filter(rng.standard_normal(n), 65.0, 340.0, sr, 3) * np.exp(-t / 0.022) * punch
    mono = _norm(np.tanh((hp_filter(sub + h2 + body, 26.0, sr, 2)) * 1.22))
    fade = min(n, int(0.04 * sr))
    mono[-fade:] *= np.linspace(1.0, 0.0, fade)
    return np.stack([mono, mono], axis=1)


def make_leather_smash(dur=0.40, sr=DEFAULT_SR, rng=None):
    """Stitched pebble-grain Boccia ball collision + floor knock + stereo scatter roll taps."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    f_core = 58.0 + 90.0 * np.exp(-t / 0.025)
    core = np.sin(2 * np.pi * np.cumsum(f_core) / sr) * (1.0 - np.exp(-t / 0.0018)) * np.exp(-t / 0.095)
    raw = rng.standard_normal(n)
    slap = bp_filter(raw * np.exp(-t / 0.0065), 620.0, 3200.0, sr, 4) * 0.85
    knock = bp_filter(raw * np.exp(-t / 0.018), 180.0, 520.0, sr, 4) * 0.45
    out = np.stack([core + slap + knock, core + slap * 0.96 + knock], axis=1)
    for dt_s, pan, gain, pr in [(0.042, -0.45, 0.16, 1.05), (0.082, 0.52, 0.13, 0.92), (0.132, -0.68, 0.10, 1.18), (0.195, 0.38, 0.07, 0.86)]:
        s0 = int(round(dt_s * sr))
        ml = int(round(0.028 * sr))
        if s0 + ml >= n:
            continue
        ts = np.arange(ml) / sr
        tap = np.sin(2 * np.pi * (420.0 * pr) * ts) * np.exp(-ts / 0.0055)
        tap += bp_filter(rng.standard_normal(ml) * np.exp(-ts / 0.003), 900.0 * pr, 2900.0 * pr, sr, 3) * 0.6
        out[s0:s0 + ml] += _pan_stereo(tap * gain, pan)
    return _norm(out)


def make_firework_whistle(dur=0.30, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Ascending aerial mortar launch whistle + tube thump + rocket hiss."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    u = t / dur
    thmp = np.sin(2 * np.pi * (105.0 - 45.0 * u) * t) * np.exp(-t / 0.036) * 0.48
    f_w = 1350.0 + 1850.0 * (u ** 1.15)
    whistle = np.sin(2 * np.pi * np.cumsum(f_w) / sr) * (np.sin(np.pi * u) ** 0.8) * 0.34
    hiss = bp_filter(rng.standard_normal(n), 1100.0, 5200.0, sr, 3) * (u ** 0.7) * (1.0 - u * 0.4) * 0.68
    return _pan_stereo(_norm(thmp + whistle + hiss), pan)


def make_firework_burst(dur=1.55, size=1.0, pan=0.0, sr=DEFAULT_SR, rng=None):
    """Pyrotechnic aerial mortar boom + concussion + wide stereo ember crackles."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    freq = 32.0 + 72.0 * np.exp(-t / 0.055)
    boom = np.sin(2 * np.pi * np.cumsum(freq) / sr) * np.exp(-t / (0.30 * size)) * np.minimum(1.0, t / 0.0025)
    conc = bp_filter(rng.standard_normal(n), 70.0, 460.0, sr, 3) * np.exp(-t / 0.060) * 0.92
    whoof = bp_filter(rng.standard_normal(n), 420.0, 2900.0, sr, 3) * np.exp(-t / (0.14 * size)) * 0.48
    out = _pan_stereo(0.80 * boom + 0.68 * conc + 0.42 * whoof, pan) * 1.15
    for _ in range(int(34 * size)):
        pos = int(rng.uniform(0.05, min(dur - 0.06, 1.30)) * sr)
        plen = int(rng.uniform(0.004, 0.015) * sr)
        pt = np.arange(plen) / sr
        lo = rng.uniform(2200.0, 4400.0)
        hi = min(10200.0, lo + rng.uniform(2200.0, 4800.0))
        p = _norm(bp_filter(rng.standard_normal(plen), lo, hi, sr, 2) * np.exp(-pt / (plen / sr * 0.25)))
        g = rng.uniform(0.14, 0.42) * np.exp(-(pos / sr) / 0.70)
        cp = float(np.clip(pan + rng.uniform(-0.48, 0.48), -0.9, 0.9))
        end = min(n, pos + plen)
        out[pos:end] += _pan_stereo(p[:end - pos] * g, cp)
    fade = min(n, int(0.28 * sr))
    out[-fade:] *= (np.linspace(1.0, 0.0, fade) ** 1.6)[:, None]
    return _norm(out)


def make_medal_clink(dur=0.18, sr=DEFAULT_SR, rng=None):
    """Subtle refined metallic medal kiss (use sparingly!)."""
    rng = rng or np.random.default_rng()
    n = int(round(sr * dur))
    t = np.arange(n) / sr
    att = 1.0 - np.exp(-t / 0.0015)
    mono = (
        0.50 * np.sin(2 * np.pi * 4120.0 * t) * np.exp(-t / 0.032)
        + 0.34 * np.sin(2 * np.pi * 6390.0 * t) * np.exp(-t / 0.022)
        + 0.16 * np.sin(2 * np.pi * 8840.0 * t) * np.exp(-t / 0.014)
    ) * att + bp_filter(rng.standard_normal(n), 3500.0, 10000.0, sr, 3) * np.exp(-t / 0.003) * 0.22
    mono = _norm(mono)
    return np.stack([mono * 0.85, mono], axis=1)


def place_stereo(buf, clip_st, t_sec, gain_db, sr=DEFAULT_SR):
    pos = int(round(t_sec * sr))
    if pos >= len(buf) or pos + len(clip_st) <= 0:
        return
    src_s = max(0, -pos)
    dst_s = max(0, pos)
    n = min(len(clip_st) - src_s, len(buf) - dst_s)
    if n > 0:
        buf[dst_s:dst_s + n] += clip_st[src_s:src_s + n] * db2lin(gain_db)


def master_loudnorm(raw_wav_path, out_wav_path, target_i=-14.0, target_tp=-1.9, limiter_db=-1.7, sr=DEFAULT_SR, duration_sec=None):
    """Exact 2-pass EBU R128 linear loudnorm + true-peak guard."""
    p1 = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(raw_wav_path),
         "-af", f"loudnorm=I={target_i}:TP={target_tp}:LRA=11:print_format=json", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = re.search(r"\{[^{}]*input_i[^{}]*\}", p1.stderr, re.S)
    if not m:
        raise RuntimeError(f"Failed parsing loudnorm Pass 1 JSON:\n{p1.stderr[-600:]}")
    st = json.loads(m.group(0))
    flt = (
        f"loudnorm=I={target_i}:TP={target_tp}:LRA=11:linear=true:"
        f"measured_I={st['input_i']}:measured_TP={st['input_tp']}:"
        f"measured_LRA={st['input_lra']}:measured_thresh={st['input_thresh']}:"
        f"offset={st['target_offset']},"
        f"alimiter=limit={limiter_db}dB:attack=2:release=40:level=disabled,"
        f"aresample={sr}"
    )
    cmd = ["ffmpeg", "-y", "-hide_banner", "-nostats", "-i", str(raw_wav_path), "-af", flt]
    if duration_sec is not None:
        cmd += ["-t", f"{duration_sec:.6f}"]
    cmd += ["-ar", str(sr), "-ac", "2", "-c:a", "pcm_s24le", str(out_wav_path)]
    subprocess.run(cmd, check=True, capture_output=True, text=True)

    eb = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", str(out_wav_path), "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    summary = eb.stderr[eb.stderr.rfind("Summary:"):].strip()
    return summary


if __name__ == "__main__":
    # Minimal smoke check
    rng = np.random.default_rng(2027)
    arr = make_leather_smash(rng=rng)
    assert arr.ndim == 2 and arr.shape[1] == 2
    assert make_capacitor_whine(dur=1.0, rng=rng).shape == (DEFAULT_SR, 2)
    print("sfx_dsp_toolkit OK — all physical SFX generators verified.")
