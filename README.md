# Boccia Video Making Skill

Production-grade AI, 3D VFX, Dual Google Flow, and tactile physical-SFX video studio for **Boccia India / Boccia Sports Federation of India (BSFI)** — packaged as a portable **Antigravity Skill** so you can clone this repository onto any new PC, sync footage from Google Drive, and immediately render broadcast-ready `1080×1920` cinema reels with zero missing context.

> **100% Media-Free Git Repo:** All `.mp4`, `.mov`, `.wav`, `.mp3`, and `.zip` masters live on **Google Drive** (`Boccia_India_Video_Studio_2027`) and are fetched on demand via [`scripts/sync_from_gdrive.py`](scripts/sync_from_gdrive.py) using [`references/GOOGLE_DRIVE_MANIFEST.json`](references/GOOGLE_DRIVE_MANIFEST.json). Only lightweight HD transparent PNG logos (`~3.4 MiB` total in `assets/logos/`), scripts, and reference manuals are committed to Git.

---

## Quickstart on a Brand-New PC

```bash
# 1. Clone this repository
git clone <your-repo-url> boccia-video-making-skill
cd boccia-video-making-skill

# 2. Install as an Antigravity Skill
mkdir -p ~/.gemini/config/skills/boccia-video-making
cp -r SKILL.md references scripts assets ~/.gemini/config/skills/boccia-video-making/

# 3. Install core Python dependencies (see references/06_NEW_PC_QUICKSTART_AND_SYNC.md for full macOS/Windows guide)
pip install opencv-python numpy pillow scipy

# 4. Sync media assets on demand from Google Drive (requires connected Antigravity gdrive CLI)
python3 scripts/sync_from_gdrive.py --list
python3 scripts/sync_from_gdrive.py --category 02_FLOW_AI_FOOTAGE --out "./boccia_workspace"
python3 scripts/sync_from_gdrive.py --category 01_FINAL_REELS --out "./boccia_workspace"

# 5. Verify any rendered MP4 against broadcast specs (-14.0 LUFS, bt709, +faststart, 0.00s drift)
python3 scripts/audit_broadcast_spec.py path/to/output.mp4
```

Then open Antigravity and say:
> *"Use the Boccia Video Making Skill to build a 9:16 New Year / 11th Nationals reel matching Ref 4 (`DhFwwFyxM5D`) with our verified AMTZ footage."*

---

## Repository Architecture

```text
boccia-video-making-skill/
├── README.md                                  # This homepage
├── SKILL.md                                   # Master Antigravity Skill playbook (rules, workflow, QA)
├── .gitignore                                 # Blocks all large media, node_modules, secrets, tokens
├── assets/
│   └── logos/                                 # 8 official HD transparent PNG logos (~3.4 MiB total)
├── references/
│   ├── 01_BRAND_CLIENT_AND_ATHLETE_BIBLE.md   # BSFI facts, 8 star athletes + eye-line coords, 23 states, 2026 milestones
│   ├── 02_GOOGLE_FLOW_WORKFLOW.md             # Dual-account flow-mcp (8787/8788), NB3 keyframes, prompts, fixes
│   ├── 03_REFERENCES_AND_REEL_CATALOG.md      # All 13+ IG refs, 5 YT refs, and 35+ completed reels catalog
│   ├── 04_3D_VFX_AND_EDITING_PLAYBOOK.md      # Pinhole 3D cloud, Apple Vision orbit, Remotion/Three.js, R2/Ref4/C/D/E recipes & clip cautions
│   ├── 05_AUDIO_MASHUP_AND_SFX_DSP.md         # Track BPM library, clean-VO mashup, tactile SFX DSP cookbook, -14 LUFS mastering
│   ├── 06_NEW_PC_QUICKSTART_AND_SYNC.md       # macOS & Windows setup, dependencies, Drive sync, troubleshooting
│   └── GOOGLE_DRIVE_MANIFEST.json             # Machine-readable Drive folder/file manifest (injected by studio sync)
└── scripts/
    ├── sync_from_gdrive.py                    # On-demand Google Drive downloader + zip extractor w/ retry backoff
    ├── audit_broadcast_spec.py                # ffprobe + ebur128 + faststart + A/V drift PASS/FAIL auditor
    ├── sfx_dsp_toolkit.py                     # Reusable physical SFX generators + 2-pass EBU R128 loudnorm
    ├── apple_vision_segment.swift             # Native macOS Apple Vision person segmentation (.accurate)
    └── templates/
        ├── ref1_3d_video_cloud_template.py    # 28-screen pinhole 3D video cloud + portal zoom-through
        ├── ref3_3d_depth_orbit_template.py    # Apple Vision 3-plane Z-occluded orbit + DOF bokeh + rim wrap
        ├── ref4_season_end_mashup_template.py # Clean VO + Djo intro mashup + vivid tactile Ref-4 SFX
        └── r2_directors_cut_template.py       # Eye-line-locked 2f cuts + 3-surface strobe + vinyl court stencil
```

---

## Completed Production Catalog (35+ Audited Masters Across 2 Sessions)

All masters are archived on Google Drive under `Boccia_India_Video_Studio_2027/01_FINAL_REELS/`:

| Series | Count | Highlights |
|---|---|---|
| **Core 11th Nationals & Pack 7** (`01`–`08` + `R1`–`R7`) | 10+ | *ExactRef1 Loser V4*, *R2 Director's Cut (WE ON GO)*, *Kodak 35mm Exclusive (The Valdons)*, *Dhurandhar Hype V4*, *AMTZ Final*, *Cinema V5/V6* |
| **Punjabi New Year 2027 5-Pack** (`09`–`13`) | 5 | *Wavy* (R2-style), *Winning Speech* (Independent), *Born To Shine* (Editorial Split), *Still Rollin* (IMAX Countdown), *Tauba Tauba* (Circle Match-Cut) |
| **3D VFX & Reference Replicas** (`14`–`18`, `17A`–`17E`) | 9 | *Ref 1 3D Video Cloud*, *Ref 2 365 Days Winner*, *Ref 3 Apple Vision Depth Orbit*, *Ref 4 Season End* (`Now Or Never`, `Wavy`, `Still Rollin`, `Uptown Funk`, `End of Beginning` Clean-VO Mashup), *Reel 18 Hunted 3D Remotion/Three.js* (`Elevated`) |
| **2026 Year-in-Review Recap Edits** (`V1`–`V7` + `RunItUp`) | 8 | *Still Rollin*, *Run It Up*, *Zinda*, *Born To Shine*, *V4 3D Memory Cloud Grand Edition*, *V5 3D Floating Memories*, *V6 365 Days*, *V7 Season End Split Wipes* |
| **3D Tactile India Map Series** | 5+ | Remotion + Three.js WebGL 60 fps FPV spline across all 23 participating states + backlit BC3 ramp + bullet-time collision |

See [`references/03_REFERENCES_AND_REEL_CATALOG.md`](references/03_REFERENCES_AND_REEL_CATALOG.md) for the exact URL, track, BPM, duration, and audit note for every single reel and reference.

---

## Core Creative & Technical Standard

- **Format:** `1080×1920` (9:16), `30 fps` CFR (or exact reference `25`/`60 fps`), `H.264 High @ L4.1`, `yuv420p`, `tv` range, `bt709` (`colorprim`, `transfer`, `colormatrix`), `+faststart` (`moov` before `mdat`)
- **Audio:** `48 kHz` stereo AAC `192–256 kbps`, 2-pass EBU R128 mastered to **`-14.0 ± 0.3 LUFS`**, **`TP <= -1.5 dBFS`**, **`0.000s` A/V drift**
- **Venue Copy Rule:** **`AMTZ CAMPUS | VISAKHAPATNAM`** only — NEVER write `EXPO CITY` unless explicitly instructed by the client
- **Typography Rule:** Never use `·` (`U+00B7`) in `DIN Alternate Bold.ttf` — always use ASCII `|` or `-`
- **Ethics Rule:** 100% authentic preservation of every athlete's face, wheelchair, BC3 ramp, and disability — zero static website photos in motion slots, zero foreign branding (`PARIS 2024`, `OMEGA`, `TOYOTA`, `KOREA`)

---

## License & Rights

Workflow scripts, templates, and documentation are maintained for **Boccia India / BSFI** production use. Official BSFI / Boccia India logos in `assets/logos/` remain property of the Boccia Sports Federation of India. Third-party commercial music tracks are **not** bundled in this repository.


---

## Companion Skill Included: `boccia-vizag-daily-shoot-studio`

This repository bundles **both** Boccia India Antigravity skills together:

1. **`SKILL.md` (repo root)** — **`boccia-video-making`**: Core editing, 3D VFX, Dual Google Flow (`8787`/`8788`), sculpted tactile SFX (`-14.0 LUFS`), **17-Reference Master Router (`UMR-01`..`UMR-17`)**, live-watch MP4 QA, and Google Drive sync (`250` files, `4.064 GB`, **public view/download link**).
2. **`companion-skills/boccia-vizag-daily-shoot-studio/`** — **`boccia-vizag-daily-shoot-studio`**: Complete 8-day on-site shooting operating system for the **11th National Boccia Championships 2027 (`3–10 January 2027`, `AMTZ CAMPUS | VISAKHAPATNAM`)** — includes 2× Retina **3D Isometric Morning Call-Sheet Infographic generator**, `G1–G8` GoPro + iPhone 17/Gimbal + DSLR court map, 16 Reel concepts (2/day), curated 40-reel IG sports-events vault map, and the nightly hybrid workflow (**iPhone → Google Drive · GoPro & DSLR → Laptop**).

### Install Both Skills on Any New PC (macOS / Linux)
```bash
git clone https://github.com/Mehardeep-Singh-GG/boccia-video-making-skill.git
mkdir -p ~/.gemini/config/skills/boccia-video-making ~/.gemini/config/skills/boccia-vizag-daily-shoot-studio
rsync -a --exclude='.git' --exclude='companion-skills' boccia-video-making-skill/ ~/.gemini/config/skills/boccia-video-making/
rsync -a --exclude='.git' boccia-video-making-skill/companion-skills/boccia-vizag-daily-shoot-studio/ ~/.gemini/config/skills/boccia-vizag-daily-shoot-studio/
```

### Public Google Drive Media Studio
- **Root Folder (Anyone with link can view/download):** https://drive.google.com/drive/folders/12ii_FIuMaJ-spXcr83JPh7DofwaObGIU
- **Full Clickable Catalog:** [`references/GOOGLE_DRIVE_INDEX.md`](references/GOOGLE_DRIVE_INDEX.md)
- **Sync onto your PC:** `python3 scripts/sync_from_gdrive.py --list` (then `--category <name>` or `--all`)


---

## Companion Skill #2 Included: `flow-mcp` (Google Flow)

- **Bundled Skill Docs:** [`companion-skills/flow-mcp/SKILL.md`](companion-skills/flow-mcp/SKILL.md)
- **Upstream `flow-mcp` Repo:** https://github.com/GTAI-1/flow-mcp.git
- **Install on New PC:**
  ```bash
  git clone https://github.com/GTAI-1/flow-mcp.git ~/flow-mcp
  cd ~/flow-mcp && npm install && npm run build
  npm run login   # sign into Google Flow manually once & leave Chrome open
  ```
- *(Never clone `flow-mcp` inside `~/Downloads`, `~/Documents`, or `~/Desktop` on macOS due to TCC/EPERM restrictions.)*

### Downloading From Google Drive (Works With OR Without Login!)
`scripts/sync_from_gdrive.py` supports **two automatic modes**:
1. **Authenticated `gdrive` CLI** (used automatically if signed in)
2. **Zero-Login Public HTTPS Fallback (`--public`)** — downloads directly from the public `anyoneWithLink` Google Drive URLs with large-file confirmation handling!
```bash
python3 scripts/sync_from_gdrive.py --list
python3 scripts/sync_from_gdrive.py --all --public --out ./boccia_workspace
```
