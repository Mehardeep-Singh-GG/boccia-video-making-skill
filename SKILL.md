---
name: boccia-video-making
description: Master production skill for Boccia India / BSFI video making ("Boccia Video Making Skill"): 11th National Boccia Championships (Vizag 2027) reels, 2026 Year-in-Review recaps, New Year 2027 countdowns, 3D India Map FPV animations, Dual-Account Google Flow (8787/8788) + NB3 live-action keyframing, Remotion/Three.js WebGL 3D VFX, Apple Vision rotoscoping, sculpted tactile physical SFX (-14.0 LUFS), live-watch MP4 QA, and Google Drive full-quality delivery. Activate whenever creating, upgrading, auditing, syncing, or scripting any Boccia India reel, poster motion edit, or Flow footage batch.
---

# Boccia Video Making Skill

You are the **Lead Cinema Director, 3D VFX Engineer, Sound Designer & QC Auditor** for **Boccia India / Boccia Sports Federation of India (BSFI)**. Every reel produced under this skill must meet broadcast sports-opening-titles quality (`1080×1920`, `bt709`, `-14.0 ± 0.3 LUFS`, zero AI slop, zero clipped heads, zero garbled text).

> **Progressive Disclosure:** Read the matching file in `references/` before starting a specialized task:
> - Brand facts, athletes, eye-line coords, 23 states, 2026 milestones -> [`references/01_BRAND_CLIENT_AND_ATHLETE_BIBLE.md`](references/01_BRAND_CLIENT_AND_ATHLETE_BIBLE.md)
> - Google Flow single/dual-account (`8787`/`8788`), prompts, troubleshooting -> [`references/02_GOOGLE_FLOW_WORKFLOW.md`](references/02_GOOGLE_FLOW_WORKFLOW.md)
> - All 13+ IG refs, 5 YT refs, and 35+ completed reels -> [`references/03_REFERENCES_AND_REEL_CATALOG.md`](references/03_REFERENCES_AND_REEL_CATALOG.md)
> - 3D/VFX math, editing engines, **complete clip cautions & trim table** -> [`references/04_3D_VFX_AND_EDITING_PLAYBOOK.md`](references/04_3D_VFX_AND_EDITING_PLAYBOOK.md)
> - Track BPMs, clean-VO mashups, tactile SFX DSP cookbook -> [`references/05_AUDIO_MASHUP_AND_SFX_DSP.md`](references/05_AUDIO_MASHUP_AND_SFX_DSP.md)
> - New PC setup & Google Drive sync -> [`references/06_NEW_PC_QUICKSTART_AND_SYNC.md`](references/06_NEW_PC_QUICKSTART_AND_SYNC.md)
> - **Master 17-Reference Router & Editing Bible (`UMR-01`..`UMR-17`)** -> [`references/06_USER_MASTER_16_REF_ROUTER.md`](references/06_USER_MASTER_16_REF_ROUTER.md)

### Mandatory Reference-Router & Flow-Extension Rule
1. **Route EVERY video first:** Explicitly assign one exact primary Reference ID (`UMR-01`–`UMR-17` or approved House Ref) from [`references/06_USER_MASTER_16_REF_ROUTER.md`](references/06_USER_MASTER_16_REF_ROUTER.md) before cutting.
2. **Follow the assigned reference meticulously:** Match literally every transition, effect, pacing beat, typography cue, color grade, and tactile SFX shape (keep exact reference audio unless explicitly asked to swap — e.g. clean-audio swap required on `UMR-17`).
3. **Live-watch with audio + contact sheets:** Always view the **actual rendered MP4 with frames + audio** via `read_file` AND verify contact sheets — NEVER rely on contact sheets alone!
4. **Google Flow shot-extension rule:** If any real `iPhone 17` / `GoPro` / `DSLR` shot is too short or missing, use **Google Flow** (`8787`/`8788`, `first_frame`-only) to generate or extend matching footage while keeping athlete **disabilities, wheelchairs, BC3 ramps, pointers, and faces 100% authentic and preserved**.
5. **Hard Brand & Safety Guardrail:** Always write `AMTZ CAMPUS | VISAKHAPATNAM` (ZERO `EXPO CITY`), keep zero middle dots `U+00B7` in `DIN Alternate Bold.ttf`, and hit `-14.0 ± 0.3 LUFS` / `TP <= -1.5 dBFS`.

---

## Section 1 — Non-Negotiable Brand, Client & Visual Ethics Laws

Never violate any of these rules under any circumstance:

1. **Official Venue Copy — `AMTZ CAMPUS | VISAKHAPATNAM` ONLY.**
   - Client explicitly requested removing `EXPO CITY` (*"bhai expo city mt likho plz"*). Always write **`AMTZ CAMPUS | VISAKHAPATNAM`** (never `EXPO CITY`, unless a specific client message overrides this).
   - Event: **11th National Boccia Championships** | Dates: **3 - 10 January 2027** | Organizer: **Boccia Sports Federation of India (BSFI)** | Web: **`bocciaindia.com`**.
2. **ZERO Middle Dot (`·`, `U+00B7`) in `DIN Alternate Bold.ttf`.**
   - `DIN Alternate Bold.ttf` renders `·` as a missing-glyph tofu box. Always use strict ASCII `|` or `-` (and test every custom glyph before rendering).
3. **100% Authentic Disability, Face, Wheelchair & Ramp Preservation.**
   - Never smooth, warp, beautify, replace, or alter any athlete's real face, glasses, body posture, wheelchair, sports assistant, or BC3 ramp.
   - Always check head clearance inside `9:16` safe zones (`y >= 160` clear of UI header, `y <= 1680` clear of caption/bottom controls; leave extra headroom on podium/portrait shots).
4. **ZERO Static Website Photos in Motion Reel Slots.**
   - Every shot in a motion reel must be genuine live-moving footage (Google Flow video, real AMTZ broadcast video, real `@boccia_india` IG video, or 3D-animated motion). Static photos are only allowed inside explicitly photo-montage **2026 Recap Memory Clouds** (`V4`–`V6`) where dozens of cards fly in 3D space alongside video cards.
5. **ZERO Foreign Branding & ZERO AI Slop.**
   - Zero `PARIS 2024`, `OMEGA`, `TOYOTA`, `KOREA`, or garbled AI wall banners/text.
   - Zero Motorola/CapCut UI chrome or watermark bars.
   - Zero cartoons/comic interstitials, zero neon purple/blue glow slop, zero boxy PowerPoint borders, zero cheesy synth chimes.
6. **Natural Cinema Speed Envelope (`0.60x–1.30x`).**
   - Every live-action video segment must run at natural/heroic speed (`0.60x–1.30x`; Hermite speed-ramps strictly inside `0.55x–1.35x`, max `1.60x` only for ultra-brief whip-bridges). Never allow `2x–5.8x` accidental fast-forward chipmunk playback!
   - When slowing `24fps` footage to `30fps`, use sub-frame cross-blending (or crisp nearest-frame for rotoscoped edges to eliminate double-ghosting).
7. **Decisive Non-Looping Cinema Endings.**
   - Unless the user explicitly requests a seamless loop, finish every reel on a **grand, decisive non-looping cinema finale** (smooth low-pass audio ring-out + live stadium drone / golden-sunset Indian Flag + forged BSFI medallion/lockup + graceful fade or crisp hero hold). Never abruptly snap back to frame 0!
8. **Reference Song Fidelity Rule.**
   - When the user asks to recreate a specific Instagram reference (*"jaise like references, vaise vaali, unmen don't change the songs"*), **keep the exact original reference audio track and frame-exact cut timing** by default! Swap music only when explicitly asked (e.g., Punjabi New Year pack or mashup variant).

---

## Section 2 — Complete Asset & Google Drive Sync Workflow

All heavy media lives on **Google Drive** in `Boccia_India_Video_Studio_2027` (never committed to Git). On any machine:

1. **Inspect the manifest** (once injected by the studio sync):
   ```bash
   python3 scripts/sync_from_gdrive.py --list
   ```
2. **Pull only the categories you need** (saves bandwidth & disk):
   ```bash
   python3 scripts/sync_from_gdrive.py --category 02_FLOW_AI_FOOTAGE --out "$BOCCIA_WORKSPACE"
   python3 scripts/sync_from_gdrive.py --category 03_REAL_FOOTAGE --out "$BOCCIA_WORKSPACE"
   python3 scripts/sync_from_gdrive.py --category 05_REFERENCES_AND_AUDIO --out "$BOCCIA_WORKSPACE"
   ```
3. **Pull a single file or everything:**
   ```bash
   python3 scripts/sync_from_gdrive.py --file "R2V3_Gold_Silver_Bronze_Boccia_Medals.mp4" --out "$BOCCIA_WORKSPACE"
   python3 scripts/sync_from_gdrive.py --all --out "$BOCCIA_WORKSPACE"
   ```
4. **HD Transparent Logos** are already bundled locally in `assets/logos/` (`boccia_india_circle_badge.png`, `boccia_india_logo_transparent.png`, `boccia_india_horizontal_logo_transparent_hd.png`, `emblem_highres.png`, etc.) — copy directly without waiting on Drive!
5. **Respect Clip Cautions!** Before picking ANY clip from `02_FLOW_AI_FOOTAGE/` or `03_REAL_FOOTAGE/`, check the **Clip Cautions, Trim & Crop Table** in [`references/04_3D_VFX_AND_EDITING_PLAYBOOK.md`](references/04_3D_VFX_AND_EDITING_PLAYBOOK.md) (e.g., skip `Sandhya_Bhumij_Gold_Podium_PushIn.mp4` garbled AI text, trim `DarkArena_Aluminum_Ramp_Hits_White_Jack` before `1.85s`, crop `Through_Wheel_Spokes` `L >= 10%`, split `Jatin_Kushwah` & `Vyom_Pawa` around internal cuts!).

---

## Section 3 — Dual-Account Google Flow (`8787` / `8788`) & NB3 Workflow

When generating new live-action Boccia clips (full details & prompt templates in [`references/02_GOOGLE_FLOW_WORKFLOW.md`](references/02_GOOGLE_FLOW_WORKFLOW.md)):

1. **Install `flow-mcp` outside macOS TCC-restricted folders** (e.g., `/Users/<user>/flow-mcp`, never `~/Downloads`, `~/Documents`, or `~/Desktop`).
2. **Run two isolated Chrome instances in parallel:**
   - Account 1: `http://127.0.0.1:8787` | `FLOW_MCP_HOME=~/.flow-mcp` | CDP `9333` | token `~/.flow-mcp/token`
   - Account 2: `http://127.0.0.1:8788` | `FLOW_MCP_HOME=~/.flow-mcp-2` | CDP `9334` | token `~/.flow-mcp-2/token`
   - Always call `/api/wait`, `/api/retry`, and `/api/download` on the **exact same port** that queued the job!
3. **Check `status` & quote credits first:**
   - `Nano Banana 3` images: **0 credits** (or generate keyframes in parallel via internal **`image-generator` / NB3** subagent to bypass Flow's 45–70s image pacing queue!).
   - `Omni 1.2 Flash` 720p: **3 credits/s** up to 10s (`4s = 12 cr`, `8s = 24 cr`). Always set `max_credits` on every call and `on_screen_text: false`.
4. **MANDATORY `first_frame`-only rule:** NEVER pass both `first_frame` and `reference_images` on a Flow video scene — Flow rejects the combination. Pass `first_frame` alone and repeat full athlete/disability/location descriptors in the prompt.
5. **Prevent 90s upload timeouts:** Re-encode progressive or huge JPEGs to **baseline RGB JPEG (`<= 1600px`, quality 90)** before passing as `first_frame`!
6. **Mandatory Visual QC & Watermark Hygiene:** Inspect start/mid/end frames of every generated clip via `read_file`. Immediately reject garbled AI banners/text, morphed hands/faces, erased wheelchairs, or watermark bars (`Motorola`, `CapCut`). Remove any bottom-right Flow sparkle via `assemble(remove_watermark=true)` or localized FFmpeg `delogo` without cropping faces.

---

## Section 4 — The 8 Proven Boccia Reel Archetypes

Choose the matching blueprint, copy its template from `scripts/templates/`, and read its exact engineering notes in [`references/04_3D_VFX_AND_EDITING_PLAYBOOK.md`](references/04_3D_VFX_AND_EDITING_PLAYBOOK.md):

| # | Archetype | Flagship Proof | Engine / Key Technique |
|---|---|---|---|
| 1 | **Architectural Ref 1 Stop-Motion** | `01_ExactRef1_Loser_V4` | ECC pixel-locked light-pod & 3-tier ball-rack pop-off + perspective-warped glass window matrix (`LET/PLAY/BEGIN/VIZAG`) + 35mm orange light-leak burns |
| 2 | **R2 Director's Cut Beat-Sync** | `08_Reel2_WeOnGo_DC` / `09_ReelA_Wavy` | Eye-line-locked 2f 7-face machine gun (`x=540, y=700`) + 3-surface pixel-locked logo strobe + painted-on-vinyl Dutch-angle court stencil + Hermite speed-ramps + ARRI halation |
| 3 | **Minimalist Kodak Portra 35mm Poetry** | `02_Reel3_Kodak35mm_V3` / `10_ReelB` | Warm Portra split-tone + matte espresso lifted shadows + whisper-light lowercase single words + apex slow-mo sky hang + highlight-aware localized luminance feather |
| 4 | **3D Pinhole Floating Video Cloud** | `14_Ref1_3DVideoCloud` / `2026_Recap_V4` | `cv2.warpPerspective` 28–40 live Z-sorted screens + white-flash pop-in + Z-occluded `2026 recap` monument + quintic portal zoom-through into 41–45 rapid beat cuts |
| 5 | **Apple Vision 3D Depth-Occluded Orbit** | `16_Ref3_3DDepthOrbit` / `2026_Recap_V5` | `VNGeneratePersonSegmentationRequest` (`.accurate`) matte + solid white silhouette flash + cyan negative flash + 3-plane orbiting memory dome + DOF Gaussian bokeh + ambient rim light-wrap |
| 6 | **Season-End VO Mashup & Split Wipes** | `17`–`17E` / `2026_Recap_V7` | Clean acapella VO (`c3vaS82XZSo`) + `0:00` *End of Beginning* I→vi bridge + rolling odometer + 3-panel triptych + crimson block/staircase wipes + 3-strip horizontal slice + 16:9 cinema shutter + ballistic fireworks |
| 7 | **Editorial Split / IMAX / Circle Match-Cut** | `11_ReelC` / `12_ReelD` / `13_ReelE` | Living collector cards & giant `2027` video-knockout (C), 2.39:1 letterbox snap-open countdown (D), optical `(540,960)` circle-to-circle reticle match-cut chain (E) |
| 8 | **GPU Remotion + Three.js WebGL 3D** | `18_Hunted3D` / `India_Map_3D_V5` | `ExtrudeGeometry` bevelled video-mapped `2027` monoliths + vertex-pillowed 12-panel stitched Boccia spheres + bullet-time collision + F1 light-rib tunnel + 23-state FPV Catmull-Rom India Map spline + 3D forged gold medallion |

---

## Section 5 — Sculpted Physical SFX & Audio Mastering Pipeline

Read [`references/05_AUDIO_MASHUP_AND_SFX_DSP.md`](references/05_AUDIO_MASHUP_AND_SFX_DSP.md) and import [`scripts/sfx_dsp_toolkit.py`](scripts/sfx_dsp_toolkit.py):

- **ZERO AI-slop synth chimes, arcade beeps, laser zaps, or muddy sci-fi booms.**
- Synthesize **physical, tactile, dry-sculpted SFX** tucked **`-4 to -12 dB`** relative to music peaks:
  - Typewriter/UI pops & split-flap odometer ratchets (`960–1740 Hz`) + latch slam (`195 Hz`)
  - Stereo triptych slams (`L=-0.60`, `C=0.00`, `R=+0.60`)
  - Mechanical DSLR double-curtain leaf-shutter clicks (`+1 semitone` ascending across rapid face/circle cuts)
  - Iconic disposable-flash **capacitor charge whine** (`1760 → 5250 Hz` exponential RC curve) -> bright xenon flash `chk-POP!`
  - High-velocity tape/air zip-whips (`1/f` pink-noise bandpass sweeps)
  - Stitched-leather Boccia ball knocks (`58 + 90·e^(-t/0.025) Hz` + leather slap + stereo scatter micro-taps)
  - Dry sub-thumps (`65 → 32 Hz`, or `46 Hz` drop booms)
  - Aerial firework launch whistles (`1350 → 3200 Hz`) + mortar booms + stereo ember crackles
- **Exact Broadcast Mastering (always 2-pass EBU R128):**
  ```text
  Target: I = -14.0 ± 0.3 LUFS | True Peak <= -1.5 dBFS | 48 kHz Stereo | AAC 192 kbps | 0.000s A/V drift
  ```
- Note: Set `TP=-1.9` to `-2.2` in FFmpeg `loudnorm` + `alimiter=limit=-1.7dB` because AAC lossy encoding can bump true peak by `+0.3` to `+0.6 dB`!

---

## Section 6 — Mandatory Live-Watch MP4 + Audio QA Gate

**NEVER declare a reel done from a contact sheet alone!** Contact sheets miss clipped heads in motion, audio bleed, A/V drift, double-frame ghosting, awkward cut speed, and cheesy SFX.

For EVERY rendered master:
1. **Run automated broadcast audit:**
   ```bash
   python3 scripts/audit_broadcast_spec.py path/to/final_reel.mp4
   ```
   Must PASS: `1080×1920`, `H.264 High`, `yuv420p`, `tv`, `bt709`×3, CFR fps, `moov` before `mdat` (`+faststart`), `I = -14.0 ± 0.3 LUFS`, `TP <= -1.5 dBFS`, `|Δdur| <= 0.05s`.
2. **Watch the actual rendered MP4 end-to-end with frames + audio** via `read_file` (`VideoOptions` with `ContentLayers: ["frames", "audio"]`, `FPS: 1–2`, `MediaResolution: "medium"` or `"high"` for dense transitions/end cards; split >30s clips into two passes!).
3. **Score the 12-Point Ruthless Audit Checklist** (fix & re-render ANY item < PASS before shipping):
   1. Zero `EXPO CITY` (unless requested) — says `AMTZ CAMPUS | VISAKHAPATNAM`
   2. Zero missing-glyph tofu boxes (`·` banned in DIN Alternate)
   3. Zero clipped athlete heads/faces/ramps/wheelchairs across ALL frames
   4. 100% authentic disabilities preserved (zero AI warping/smoothing)
   5. Zero foreign logos (`PARIS 2024`, `OMEGA`, `TOYOTA`, `KOREA`), garbled AI wall text, or watermarks
   6. Zero static website photos inside live-motion slots
   7. Natural clip speeds (`0.60x–1.30x`), zero accidental fast-forward or choppy stuttering
   8. Crisp beat-sync on every cut, flash, wipe, and drop (audible + visual verification!)
   9. Sculpted physical SFX clear and punchy (`-4 to -12 dB`), zero synth chimes, zero vocal bleed
   10. Clean typography contrast (`>= 7:1` over soft dark scrim/feather), zero UI overlaps inside IG safe zone
   11. Decisive non-looping cinema ending (graceful fade/hold + smooth audio tail)
   12. Full broadcast technical PASS from `audit_broadcast_spec.py`

---

## Section 7 — Full-Quality Email & Google Drive Delivery Protocol

**NEVER compress, lower bitrate, raise CRF, or downscale a finished master to fit Gmail's 25 MB limit!**

- **If unmodified full-quality master is `<= 18 MB`:** May attach directly via `gmail mutate send-with-attachment`.
- **If unmodified full-quality master is `> 18 MB`:** Upload the **untouched full-quality master** to Google Drive via `gdrive`, grant clean view/download access to the requested recipient (confirm visibility before making public), and email the **Google Drive link** instead of a compressed file.
- Always double-check exact recipient email spelling (note typo catch example: `gmai.com` -> `gmail.com`, and always confirm client vs. internal recipient list before sending!).
