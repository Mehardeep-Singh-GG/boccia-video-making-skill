#!/usr/bin/env python3
"""
sync_from_gdrive.py — On-Demand Google Drive Media Sync for Boccia Video Making Skill.

Reads references/GOOGLE_DRIVE_MANIFEST.json and downloads only the requested
categories, files, or entire studio archive via the authenticated `gdrive` CLI.
Automatically unzips .zip archives unless --no-unzip is passed.

Usage:
  python3 scripts/sync_from_gdrive.py --list
  python3 scripts/sync_from_gdrive.py --category 02_FLOW_AI_FOOTAGE --out ./boccia_workspace
  python3 scripts/sync_from_gdrive.py --file "17E_Ref4_CleanVO_EndOfBeginning_Mashup_9x16.mp4" --out ./boccia_workspace
  python3 scripts/sync_from_gdrive.py --all --out ./boccia_workspace
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path

DEFAULT_MANIFEST = Path(__file__).resolve().parent.parent / "references" / "GOOGLE_DRIVE_MANIFEST.json"


def _human_size(num_bytes):
    if num_bytes is None:
        return "?"
    v = float(num_bytes)
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if v < 1024.0 or unit == "TB":
            return f"{v:.1f} {unit}" if unit != "B" else f"{int(v)} B"
        v /= 1024.0
    return f"{num_bytes} B"


def normalize_manifest_entries(data):
    """Support flexible manifest schemas (files list and/or nested categories dict)."""
    entries = []
    seen_ids = set()

    def add_item(item, fallback_cat=""):
        if not isinstance(item, dict):
            return
        fid = item.get("file_id") or item.get("id") or item.get("drive_id")
        if not fid or fid in seen_ids:
            return
        name = item.get("name") or item.get("filename") or os.path.basename(str(item.get("path") or "")) or fid
        rel_path = item.get("rel_path") or item.get("path") or item.get("local_path") or ""
        category = item.get("category") or item.get("folder") or fallback_cat or ""
        if not rel_path:
            rel_path = os.path.join(category, name) if category else name
        size = item.get("size_bytes") or item.get("size")
        mime = item.get("mime_type") or item.get("mimeType") or ""
        if mime == "application/vnd.google-apps.folder":
            return
        seen_ids.add(fid)
        entries.append({
            "file_id": str(fid),
            "name": str(name),
            "rel_path": str(rel_path).lstrip("/\\"),
            "category": str(category or os.path.dirname(rel_path)).replace("\\", "/"),
            "size_bytes": int(size) if isinstance(size, (int, float)) else None,
            "mime_type": str(mime),
        })

    if isinstance(data.get("files"), list):
        for it in data["files"]:
            add_item(it)

    cats = data.get("categories")
    if isinstance(cats, dict):
        for cat_name, payload in cats.items():
            if isinstance(payload, list):
                for it in payload:
                    add_item(it, fallback_cat=cat_name)
            elif isinstance(payload, dict):
                if isinstance(payload.get("files"), list):
                    for it in payload["files"]:
                        add_item(it, fallback_cat=cat_name)
                if isinstance(payload.get("subfolders"), dict):
                    for sub_name, sub_val in payload["subfolders"].items():
                        sub_files = sub_val.get("files", []) if isinstance(sub_val, dict) else (sub_val if isinstance(sub_val, list) else [])
                        for it in sub_files:
                            add_item(it, fallback_cat=f"{cat_name}/{sub_name}")

    return entries


def check_gdrive_cli():
    if shutil.which("gdrive") is None:
        print("ERROR: `gdrive` CLI not found on PATH.", file=sys.stderr)
        print("Install/enable the Google Drive plugin inside Antigravity and sign in first.", file=sys.stderr)
        sys.exit(2)


def download_file_with_retry(file_id, dst_path: Path, retries=3, dry_run=False):
    dst_path.parent.mkdir(parents=True, exist_ok=True)
    if dry_run:
        print(f"  [DRY-RUN] gdrive readonly download {file_id} -> {dst_path}")
        return True

    cmd = ["gdrive", "readonly", "download", file_id, "-o", str(dst_path)]
    for attempt in range(1, retries + 1):
        try:
            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode == 0 and dst_path.exists() and dst_path.stat().st_size > 0:
                return True
            # Fallback syntax variant if CLI expects --output or positional path
            if attempt == 1 and ("unknown flag" in (res.stderr or "").lower() or "usage:" in (res.stderr or "").lower()):
                alt_cmd = ["gdrive", "readonly", "download", file_id, "--out", str(dst_path)]
                res2 = subprocess.run(alt_cmd, capture_output=True, text=True)
                if res2.returncode == 0 and dst_path.exists() and dst_path.stat().st_size > 0:
                    return True
                err_msg = (res2.stderr or res.stderr or "").strip()
            else:
                err_msg = (res.stderr or res.stdout or "").strip()
            print(f"  [WARN] Attempt {attempt}/{retries} failed for {dst_path.name}: {err_msg[:220]}")
        except Exception as exc:
            print(f"  [WARN] Attempt {attempt}/{retries} error for {dst_path.name}: {exc}")
        if attempt < retries:
            time.sleep(2.0 * attempt)
    return False


def maybe_unzip(path: Path, remove_zip=False):
    if path.suffix.lower() != ".zip" or not path.exists():
        return
    target_dir = path.parent / path.stem
    print(f"  [UNZIP] {path.name} -> {target_dir}")
    target_dir.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "r") as zf:
        # Zip-slip path safety check
        base = target_dir.resolve()
        for member in zf.infolist():
            dest = (target_dir / member.filename).resolve()
            if not str(dest).startswith(str(base)):
                raise RuntimeError(f"Unsafe zip path blocked: {member.filename}")
        zf.extractall(target_dir)
    if remove_zip:
        path.unlink()


def main():
    parser = argparse.ArgumentParser(description="Sync Boccia India video studio assets from Google Drive.")
    parser.add_argument("--manifest", type=Path, default=DEFAULT_MANIFEST, help="Path to GOOGLE_DRIVE_MANIFEST.json")
    parser.add_argument("--list", action="store_true", help="List categories and file counts in the manifest")
    parser.add_argument("--category", action="append", default=[], help="Folder/category prefix to download (repeatable)")
    parser.add_argument("--file", dest="files", action="append", default=[], help="Specific filename or substring to download (repeatable)")
    parser.add_argument("--all", action="store_true", help="Download all files in the manifest")
    parser.add_argument("--out", type=Path, default=Path(os.environ.get("BOCCIA_WORKSPACE", "./boccia_workspace")), help="Local output root")
    parser.add_argument("--skip-existing", action="store_true", default=True, help="Skip files already present with matching size")
    parser.add_argument("--overwrite", action="store_true", help="Re-download even if local file exists")
    parser.add_argument("--no-unzip", action="store_true", help="Do not auto-extract .zip packs")
    parser.add_argument("--remove-zip", action="store_true", help="Delete .zip after successful extraction")
    parser.add_argument("--retries", type=int, default=3, help="Retry attempts per file")
    parser.add_argument("--dry-run", action="store_true", help="Show actions without downloading")
    args = parser.parse_args()

    if not args.manifest.exists():
        print(f"ERROR: Manifest not found: {args.manifest}", file=sys.stderr)
        sys.exit(2)

    data = json.loads(args.manifest.read_text(encoding="utf-8"))
    if data.get("_status") == "PLACEHOLDER_TO_BE_INJECTED" and not data.get("files") and not data.get("categories"):
        print("NOTICE: GOOGLE_DRIVE_MANIFEST.json is currently a placeholder waiting for the live Drive index.")
        print(f"Root target folder: {data.get('root_folder_name', 'Boccia_India_Video_Studio_2027')}")
        sys.exit(0)

    entries = normalize_manifest_entries(data)
    if args.list or (not args.all and not args.category and not args.files):
        by_cat = {}
        for e in entries:
            top = e["category"].split("/")[0] if e["category"] else "(root)"
            by_cat.setdefault(top, []).append(e)
        print(f"Manifest: {args.manifest} | Total files: {len(entries)}")
        for cat in sorted(by_cat):
            tot_b = sum(x["size_bytes"] or 0 for x in by_cat[cat])
            print(f"  - {cat:38s} {len(by_cat[cat]):4d} files  ({_human_size(tot_b)})")
        if args.files:
            print("\nMatching --file:")
        elif not args.list:
            print("\nPass --category <name>, --file <name>, or --all to download.")
        return

    selected = []
    if args.all:
        selected = entries
    else:
        for e in entries:
            cat_match = any(e["category"].startswith(c.rstrip("/")) or e["rel_path"].startswith(c.rstrip("/")) for c in args.category)
            file_match = any(q.lower() in e["name"].lower() or q.lower() in e["rel_path"].lower() for q in args.files)
            if cat_match or file_match:
                selected.append(e)

    if not selected:
        print("No files matched your filter. Run with --list to inspect categories.")
        sys.exit(1)

    if not args.dry_run:
        check_gdrive_cli()

    tot_bytes = sum(e["size_bytes"] or 0 for e in selected)
    print(f"Downloading {len(selected)} file(s) (~{_human_size(tot_bytes)}) -> {args.out}")
    ok_count = 0
    fail_list = []

    for idx, e in enumerate(selected, 1):
        dst = args.out / e["rel_path"]
        if not args.overwrite and args.skip_existing and dst.exists():
            if e["size_bytes"] is None or dst.stat().st_size == e["size_bytes"]:
                print(f"[{idx}/{len(selected)}] SKIP (exists): {e['rel_path']}")
                ok_count += 1
                continue
        print(f"[{idx}/{len(selected)}] GET {_human_size(e['size_bytes']):>9s}  {e['rel_path']}")
        if download_file_with_retry(e["file_id"], dst, retries=args.retries, dry_run=args.dry_run):
            ok_count += 1
            if not args.dry_run and not args.no_unzip:
                maybe_unzip(dst, remove_zip=args.remove_zip)
        else:
            fail_list.append(e["rel_path"])

    print(f"\nDONE: {ok_count}/{len(selected)} succeeded, {len(fail_list)} failed.")
    if fail_list:
        for p in fail_list:
            print(f"  FAILED: {p}")
        sys.exit(1)


if __name__ == "__main__":
    main()
