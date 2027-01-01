#!/usr/bin/env python3
"""Generate a day's Morning Call-Sheet Infographic PNG and prepare/send it via Gmail CLI.

SAFE DEFAULT: Always runs in --dry-run mode unless --send is explicitly passed!
Enforces AMTZ CAMPUS | VISAKHAPATNAM (zero 'EXPO CITY') and full-quality PNG attachment.
"""
from __future__ import annotations

import argparse
import json
import os
import shlex
import subprocess
from pathlib import Path

from generate_daily_infographic import DEFAULT_DATA, render_day_infographic

_WS = os.environ.get("BOCCIA_WORKSPACE", "").strip()
DEFAULT_OUT_DIR = (
    Path(_WS) / "06_PROJECTS_AND_SCRIPTS" / "06_Vizag_Daily_Shoot_Studio" / "CallSheets"
    if _WS
    else Path.cwd() / "CallSheets"
)


def build_email_content(day_data: dict) -> tuple[str, str]:
    d = day_data["day"]
    r1 = day_data["reel_1"]
    r2 = day_data["reel_2"]
    dslr = day_data["dslr_posts"][0]
    subject = f"[VIZAG DAY 0{d} CALL-SHEET] {day_data['phase']} | {day_data['date_label']} | AMTZ Campus"
    body = f"""Good morning! Here is your Day 0{d} ({day_data['weekday']}, {day_data['date_label']}) Visual Call-Sheet for the 11th National Boccia Championships 2027 at AMTZ Campus, Visakhapatnam.

TODAY'S PHASE: {day_data['phase']}
ITINERARY:
""" + "\n".join(f"  - {s['time']}  {s['label']}" for s in day_data["itinerary_slots"]) + f"""

REEL 1 ({r1['code']}): {r1['title']}
  Ref: {r1['ref_file']}
  Tough VFX: {r1['tough_vfx']}

REEL 2 ({r2['code']}): {r2['title']}
  Ref: {r2['ref_file']}
  Tough VFX: {r2['tough_vfx']}

DSLR PHOTO POST: {dslr['title']}
  Settings: {dslr['lens']}
  Note: Always kneel at seated athlete eye level (~1.1m). Zero flash near live courts.

TONIGHT'S 15-MIN DROP:
  {day_data['nightly_tip']}

See attached 3D Isometric Keynote Call-Sheet PNG (save to Favorites on your phone for instant court-side reference!).
iPhone 17 footage -> Google Drive | GoPro & DSLR -> Laptop directly.
"""
    if "expo city" in (subject + body).lower():
        raise ValueError("Forbidden phrase 'EXPO CITY' detected in email payload!")
    return subject, body


def main():
    parser = argparse.ArgumentParser(description="Stage or send Vizag 2027 morning call-sheet email.")
    parser.add_argument("--day", type=int, required=True, help="Day number (1-8)")
    parser.add_argument("--to", type=str, required=True, help="Recipient email address")
    parser.add_argument("--out-png", type=str, default=None, help="Custom PNG output path")
    parser.add_argument("--data", type=str, default=str(DEFAULT_DATA), help="Path to vizag_8day_plans.json")
    parser.add_argument("--send", action="store_true", help="Actually send via gmail CLI (omit for safe dry-run)")
    parser.add_argument("--dry-run", action="store_true", help="Print command & payload without sending (default)")
    args = parser.parse_args()

    with open(args.data, "r", encoding="utf-8") as fh:
        data = json.load(fh)
    day_data = next((x for x in data["days"] if x["day"] == args.day), None)
    if not day_data:
        raise SystemExit(f"Day {args.day} not found in {args.data}")

    png_path = Path(args.out_png) if args.out_png else DEFAULT_OUT_DIR / f"Day0{args.day}_Morning_CallSheet_Infographic.png"
    render_day_infographic(args.day, png_path, Path(args.data))
    subject, body = build_email_content(day_data)

    cmd = [
        "gmail", "mutate", "send-with-attachment",
        "--to", args.to,
        "--subject", subject,
        "--body", body,
        "--attachment", str(png_path),
    ]

    size_kb = png_path.stat().st_size / 1024
    print(f"[PNG READY] {png_path} ({size_kb:.1f} KB)")
    if not args.send:
        print("\n[DRY-RUN MODE — NOTHING SENT]")
        print(f"TO: {args.to}")
        print(f"SUBJECT: {subject}")
        print(f"BODY:\n{body}")
        print("COMMAND:\n  " + " ".join(shlex.quote(c) for c in cmd))
        return

    if png_path.stat().st_size > 18 * 1024 * 1024:
        raise SystemExit("Attachment exceeds 18 MB safe limit — upload to Google Drive instead!")
    subprocess.run(cmd, check=True)
    print(f"[SENT] Delivered Day 0{args.day} call-sheet to {args.to}")


if __name__ == "__main__":
    main()
