# 06 — New PC Quickstart & Google Drive Sync Guide

Jump onto a **brand-new macOS or Windows PC** and start producing cinema-grade Boccia India reels in ~10 minutes.

---

## 1. Prerequisites Matrix

| Tool | Purpose | macOS Install | Windows Install |
|---|---|---|---|
| **FFmpeg + FFprobe** | Video encoding, `bt709`, `ebur128`, muxing | `brew install ffmpeg` | `winget install Gyan.FFmpeg` |
| **Python 3.10+** | Core OpenCV/PIL/DSP render engines | `brew install python@3.11` | `winget install Python.Python.3.11` |
| **Python Packages** | `cv2`, `numpy`, `pillow`, `scipy`, `fontTools` | `pip3 install opencv-python numpy pillow scipy fonttools` | `pip install opencv-python numpy pillow scipy fonttools` |
| **Node.js 20+ & npm** | Remotion + Three.js WebGL, `yt-dlp` JS runtime, `flow-mcp` | `brew install node` | `winget install OpenJS.NodeJS.LTS` |
| **`yt-dlp`** | Reference reels & clean audio extraction (`--js-runtimes node`) | `brew install yt-dlp` | `winget install yt-dlp.yt-dlp` |
| **`instaloader`** | Archiving `@boccia_india` IG posts | `pip3 install instaloader` | `pip install instaloader` |
| **Xcode CLI Tools** | Native Apple Vision rotoscoping (`person_seg.swift`) | `xcode-select --install` | *(macOS-only; see note below)* |
| **Antigravity Plugins** | `gdrive` (Drive sync) & `gmail` (delivery) | Sign in via Plugins Manager | Sign in via Plugins Manager |

> **Windows Note for Rotoscoping:** `scripts/apple_vision_segment.swift` uses macOS's native Apple Vision framework (zero model downloads, crisp `.accurate` matte). On Windows/Linux, substitute `rembg` or `mediapipe` Selfie Segmentation to export matching grayscale PNG mattes (`hero_masks/f_%04d.png`) and encode to `ffv1` MKV.

---

## 2. Clone Repo & Install Antigravity Skill

### macOS / Linux
```bash
git clone <your-repo-url> ~/boccia-video-making-skill
cd ~/boccia-video-making-skill

mkdir -p ~/.gemini/config/skills/boccia-video-making
cp -r SKILL.md references scripts assets ~/.gemini/config/skills/boccia-video-making/
```

### Windows (PowerShell)
```powershell
git clone <your-repo-url> "$HOME\boccia-video-making-skill"
cd "$HOME\boccia-video-making-skill"

New-Item -ItemType Directory -Force -Path "$HOME\.gemini\config\skills\boccia-video-making"
Copy-Item -Recurse -Force SKILL.md, references, scripts, assets "$HOME\.gemini\config\skills\boccia-video-making\"
```

---

## 3. Sync Media From Google Drive (`scripts/sync_from_gdrive.py`)

All heavy video/audio files live on Google Drive in **`Boccia_India_Video_Studio_2027`** and are indexed in `references/GOOGLE_DRIVE_MANIFEST.json`.

1. **Verify `gdrive` auth** (via Antigravity Plugins Manager -> Google Drive).
2. **List everything available in the manifest:**
   ```bash
   python3 scripts/sync_from_gdrive.py --list
   ```
3. **Choose your workspace directory** (keep consistent via env var `BOCCIA_WORKSPACE`):
   ```bash
   export BOCCIA_WORKSPACE="$HOME/boccia_shooting"
   ```
4. **Pull only what you need (saves time & disk!):**
   ```bash
   # Pull Flow AI live-action footage (all star athletes, balls, ramps, 2026 animated clips)
   python3 scripts/sync_from_gdrive.py --category 02_FLOW_AI_FOOTAGE --out "$BOCCIA_WORKSPACE"

   # Pull real AMTZ Vizag broadcast footage & @boccia_india archive
   python3 scripts/sync_from_gdrive.py --category 03_REAL_FOOTAGE --out "$BOCCIA_WORKSPACE"

   # Pull audio tracks & reference videos
   python3 scripts/sync_from_gdrive.py --category 05_REFERENCES_AND_AUDIO --out "$BOCCIA_WORKSPACE"

   # Pull a single specific file
   python3 scripts/sync_from_gdrive.py --file "17E_Ref4_CleanVO_EndOfBeginning_Mashup_9x16.mp4" --out "$BOCCIA_WORKSPACE"

   # Pull ALL categories (including 01_FINAL_REELS + source projects!)
   python3 scripts/sync_from_gdrive.py --all --out "$BOCCIA_WORKSPACE"
   ```
   *(Any `.zip` packs in the manifest are automatically unzipped into their matching folder when `--no-unzip` is not set!)*

---

## 4. Set Up Google Flow (`flow-mcp`) — Optional (Only When Generating New Clips)

1. Install `flow-mcp` **outside** TCC-restricted folders (`~/flow-mcp`, **never** `~/Downloads`, `~/Documents`, or `~/Desktop` on macOS).
2. Run `cd ~/flow-mcp && npm install && npm run build`.
3. Sign in manually once for Account 1 (`npm run login` -> port `8787`, CDP `9333`, `~/.flow-mcp`).
4. Optional Account 2: set `FLOW_MCP_HOME=~/.flow-mcp-2 FLOW_MCP_CDP_PORT=9334 FLOW_MCP_PORT=8788` and sign in manually in the second isolated Chrome window.
5. Verify both respond:
   ```bash
   curl -s http://127.0.0.1:8787/api/health
   curl -s http://127.0.0.1:8788/api/health
   ```

---

## 5. Run a Smoke Test on Your New PC

```bash
# 1. Verify syntax of every script in the skill
python3 -m py_compile scripts/*.py scripts/templates/*.py

# 2. Verify SFX DSP toolkit synthesizes cleanly (writes a 3s test WAV to /tmp)
python3 -c "import sys; sys.path.insert(0,'scripts'); import sfx_dsp_toolkit as s; print('SFX OK:', s.make_leather_smash()[0].shape)"

# 3. Audit any synced final MP4 end-to-end
python3 scripts/audit_broadcast_spec.py "$BOCCIA_WORKSPACE/01_FINAL_REELS/17E_Ref4_CleanVO_EndOfBeginning_Mashup_9x16.mp4"
```

---

## 6. Fonts on Non-macOS Machines

Our scripts default to macOS system font paths (`/System/Library/Fonts/Supplemental/DIN Condensed Bold.ttf`, `DIN Alternate Bold.ttf`, `HelveticaNeue.ttc`, `Didot.ttc`, `SnellRoundhand.ttc`). On **Windows/Linux**, map them cleanly to closest metric equivalents:
- `DIN Condensed Bold` -> `Barlow Condensed Bold` / `Oswald Bold` / `Bebas Neue`
- `DIN Alternate Bold` -> `Barlow SemiCondensed Bold` / `Roboto Condensed Bold`
- `Helvetica Neue Light` -> `Inter Light` / `Helvetica`
- `Didot / Bodoni 72` -> `Playfair Display Bold` / `Bodoni Moda`
- `Snell Roundhand` -> `Pinyon Script` / `Great Vibes`

Remember: **Always test `|` / `-` separators visually — never use `·` (`U+00B7`) in DIN Alternate!**
