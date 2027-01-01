#!/usr/bin/env python3
"""
audit_broadcast_spec.py — Broadcast Technical Spec Auditor for Boccia India Reels.

Verifies every rendered MP4 against our mandatory delivery gates:
  - Resolution: 1080x1920 (9:16 portrait; override via --width/--height)
  - Video Codec: H.264 (avc1) High Profile, yuv420p, tv range, bt709 x3
  - Audio Codec: AAC 48 kHz stereo
  - Loudness (EBU R128): I = -14.0 +/- 0.3 LUFS, True Peak <= -1.5 dBFS
  - Container: +faststart (`moov` atom before `mdat` atom)
  - Sync: |video_duration - audio_duration| <= 0.05s

Usage:
  python3 scripts/audit_broadcast_spec.py path/to/final_reel.mp4
  python3 scripts/audit_broadcast_spec.py path/to/reel.mp4 --json
"""

import argparse
import json
import os
import re
import struct
import subprocess
import sys


def parse_fps(rate_str):
    if not rate_str or rate_str == "0/0":
        return 0.0
    if "/" in rate_str:
        num, den = rate_str.split("/", 1)
        return float(num) / max(1.0, float(den))
    return float(rate_str)


def check_faststart_moov_before_mdat(mp4_path):
    """Parse top-level ISO BMFF atoms to confirm `moov` appears before `mdat`."""
    moov_off = None
    mdat_off = None
    file_size = os.path.getsize(mp4_path)
    pos = 0
    with open(mp4_path, "rb") as f:
        while pos + 8 <= file_size:
            f.seek(pos)
            hdr = f.read(8)
            if len(hdr) < 8:
                break
            size, atom = struct.unpack(">I4s", hdr)
            name = atom.decode("latin1", errors="replace")
            if size == 1:
                ext = f.read(8)
                if len(ext) < 8:
                    break
                size = struct.unpack(">Q", ext)[0]
            elif size == 0:
                size = file_size - pos
            if name == "moov" and moov_off is None:
                moov_off = pos
            elif name == "mdat" and mdat_off is None:
                mdat_off = pos
            if size < 8:
                break
            pos += size
    return (moov_off is not None and mdat_off is not None and moov_off < mdat_off), moov_off, mdat_off


def run_ffprobe(mp4_path):
    res = subprocess.run(
        ["ffprobe", "-v", "error", "-print_format", "json", "-show_format", "-show_streams", mp4_path],
        capture_output=True, text=True, check=True,
    )
    return json.loads(res.stdout)


def run_ebur128(mp4_path):
    res = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", mp4_path, "-af", "ebur128=peak=true", "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    summary = res.stderr[res.stderr.rfind("Summary:"):] if "Summary:" in res.stderr else res.stderr[-800:]
    mi = re.search(r"Integrated loudness:\s*I:\s*([-\d.]+)\s*LUFS", summary, re.S)
    mp = re.search(r"True peak:\s*Peak:\s*([-\d.]+)\s*dBFS", summary, re.S)
    ml = re.search(r"Loudness range:\s*LRA:\s*([-\d.]+)\s*LU", summary, re.S)
    return (
        float(mi.group(1)) if mi else None,
        float(mp.group(1)) if mp else None,
        float(ml.group(1)) if ml else None,
    )


def audit_file(mp4_path, exp_w=1080, exp_h=1920, lufs_target=-14.0, lufs_tol=0.35, tp_max=-1.5, max_drift=0.05):
    if not os.path.exists(mp4_path):
        raise FileNotFoundError(mp4_path)

    probe = run_ffprobe(mp4_path)
    streams = probe.get("streams", [])
    v_stream = next((s for s in streams if s.get("codec_type") == "video"), None)
    a_stream = next((s for s in streams if s.get("codec_type") == "audio"), None)
    if v_stream is None:
        raise RuntimeError("No video stream found!")

    size_mb = os.path.getsize(mp4_path) / (1024 * 1024)
    faststart_ok, moov_off, mdat_off = check_faststart_moov_before_mdat(mp4_path)
    lufs_i, tp_db, lra = run_ebur128(mp4_path) if a_stream else (None, None, None)

    v_dur = float(v_stream.get("duration") or probe["format"].get("duration") or 0.0)
    a_dur = float(a_stream.get("duration") or 0.0) if a_stream else 0.0
    drift = abs(v_dur - a_dur) if a_stream else 0.0
    r_fps = parse_fps(v_stream.get("r_frame_rate"))
    avg_fps = parse_fps(v_stream.get("avg_frame_rate"))
    cfr_ok = abs(r_fps - avg_fps) <= 0.05 if avg_fps > 0 else False

    checks = []

    def chk(name, ok, value, expected):
        checks.append({"check": name, "status": "PASS" if ok else "FAIL", "value": str(value), "expected": str(expected)})

    chk("Resolution", v_stream.get("width") == exp_w and v_stream.get("height") == exp_h,
        f"{v_stream.get('width')}x{v_stream.get('height')}", f"{exp_w}x{exp_h}")
    chk("Video Codec", v_stream.get("codec_name") == "h264", v_stream.get("codec_name"), "h264")
    chk("H.264 Profile", "high" in str(v_stream.get("profile", "")).lower(), v_stream.get("profile"), "High")
    chk("Pixel Format", v_stream.get("pix_fmt") == "yuv420p", v_stream.get("pix_fmt"), "yuv420p")
    chk("Color Range", v_stream.get("color_range") == "tv", v_stream.get("color_range"), "tv")
    cs_ok = (v_stream.get("color_space") == "bt709"
             and v_stream.get("color_primaries") == "bt709"
             and v_stream.get("color_transfer") == "bt709")
    chk("BT.709 Tags x3", cs_ok,
        f"{v_stream.get('color_space')}/{v_stream.get('color_primaries')}/{v_stream.get('color_transfer')}",
        "bt709/bt709/bt709")
    chk("CFR Frame Rate", cfr_ok, f"r={r_fps:.3f} avg={avg_fps:.3f}", "r == avg (CFR)")
    chk("Faststart (moov < mdat)", faststart_ok, f"moov={moov_off} mdat={mdat_off}", "moov < mdat")

    if a_stream:
        chk("Audio Codec", a_stream.get("codec_name") == "aac", a_stream.get("codec_name"), "aac")
        chk("Audio Sample Rate", str(a_stream.get("sample_rate")) == "48000", a_stream.get("sample_rate"), "48000")
        chk("Audio Channels", int(a_stream.get("channels", 0)) == 2, a_stream.get("channels"), "2 (stereo)")
        chk("A/V Drift", drift <= max_drift, f"{drift:.4f}s (v={v_dur:.3f}s a={a_dur:.3f}s)", f"<= {max_drift:.2f}s")
        chk("Integrated Loudness", lufs_i is not None and abs(lufs_i - lufs_target) <= lufs_tol,
            f"{lufs_i:.2f} LUFS" if lufs_i is not None else "N/A", f"{lufs_target:.1f} +/- {lufs_tol:.2f} LUFS")
        chk("True Peak", tp_db is not None and tp_db <= tp_max,
            f"{tp_db:.2f} dBFS" if tp_db is not None else "N/A", f"<= {tp_max:.1f} dBFS")
    else:
        chk("Audio Stream", False, "missing", "AAC 48kHz stereo")

    all_pass = all(c["status"] == "PASS" for c in checks)
    return {
        "file": os.path.abspath(mp4_path),
        "size_mb": round(size_mb, 2),
        "email_delivery": "DIRECT_GMAIL_OK (<=18 MB)" if size_mb <= 18.0 else "UPLOAD_TO_GDRIVE (>18 MB, never compress!)",
        "duration_sec": round(v_dur, 3),
        "lra_lu": lra,
        "overall": "PASS" if all_pass else "FAIL",
        "checks": checks,
    }


def main():
    parser = argparse.ArgumentParser(description="Audit rendered Boccia reel MP4 against broadcast specs.")
    parser.add_argument("mp4", help="Path to MP4 file")
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--lufs-tol", type=float, default=0.35)
    parser.add_argument("--tp-max", type=float, default=-1.5)
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    args = parser.parse_args()

    report = audit_file(args.mp4, exp_w=args.width, exp_h=args.height, lufs_tol=args.lufs_tol, tp_max=args.tp_max)
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"=== BROADCAST AUDIT: {os.path.basename(report['file'])} ===")
        print(f"Size: {report['size_mb']:.2f} MB | Duration: {report['duration_sec']:.3f}s | Delivery: {report['email_delivery']}")
        print("-" * 78)
        for c in report["checks"]:
            mark = "PASS" if c["status"] == "PASS" else "FAIL"
            print(f"[{mark}] {c['check']:24s} | {c['value']:30s} (exp: {c['expected']})")
        print("-" * 78)
        print(f"OVERALL VERDICT: {report['overall']}")
    sys.exit(0 if report["overall"] == "PASS" else 1)


if __name__ == "__main__":
    main()
