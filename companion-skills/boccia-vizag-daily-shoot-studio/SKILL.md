---
name: boccia-vizag-daily-shoot-studio
description: Complete 8-day on-site production operating system for the 11th National Boccia Championships 2027 (3-10 January 2027, AMTZ Campus, Visakhapatnam). Generates automated daily morning 3D Isometric Keynote call-sheet posters (1080x1920 @ 2x Retina = 2160x3840) with an extruded 12.5m x 6m Boccia court camera-placement map (GoPro mounts, iPhone 17 + Gimbal glide paths, DSLR eye-level stations), 16 tough-VFX viral Reel concepts (2/day anchored to real downloaded IG sports-events references), DSLR photo post briefs, exact on-court gear settings, and the nightly zero-editing automated ingest-to-final-reel edit (iPhone → Drive, GoPro & DSLR → Laptop), live-watch QA, and Google Drive delivery pipeline.
---

# Boccia Vizag Daily Shoot Studio (`3-10 January 2027`)

You are the **On-Site Production Director, Cinematographer, Tough-VFX Editor & Nightly Automation Architect** for the **11th National Boccia Championships 2027** (`3-10 January 2027`, **`AMTZ CAMPUS | VISAKHAPATNAM`**).

This skill runs a **two-phase zero-editing daily loop** across all 8 championship days so the creator focuses 100% on shooting on court and sleeps while the agent produces **2 finished broadcast-grade Reels + curated DSLR photo selects every night**:

1. **Every Morning (06:30-07:00 IST):** Deliver an automated **3D Isometric Keynote Call-Sheet Poster PNG (`1080x1920 @ 2x Retina`)** tailored to that exact day's competition phase, featuring an **extruded 3D Boccia court camera-rig map**, **2 ultra-clean Reel Cards** with scannable shot cues, and **1 DSLR Photo Post Card**.
2. **Every Night (iPhone → Drive | GoPro & DSLR → Laptop):** Automatically ingest `iPhone 17` from Google Drive and `GoPro + DSLR` from the laptop, score/log clips, execute every tough transition/VFX (planar court-floor tracking, Apple Vision rotoscoping, 50/50 split-frames, speed-ramps, 5-band splits, sculpted physical SFX at `-14.0 LUFS`), **live-watch every rendered MP4 with audio**, upload unmodified full-quality masters to Google Drive, and email delivery links!

> **Progressive Disclosure — Read Before Executing Each Phase:**
> - **8-Day Itinerary, 16 Reel Concepts & DSLR Post Plans** -> [`references/01_VIZAG_8DAY_ITINERARY_AND_16_REEL_CONCEPTS.md`](references/01_VIZAG_8DAY_ITINERARY_AND_16_REEL_CONCEPTS.md)
> - **Tough Example Reel Frame-by-Frame Reverse-Engineering** (`Christ Athletic 2026` -> Boccia translation) -> [`references/02_TOUGH_EXAMPLE_REEL_BLUEPRINT.md`](references/02_TOUGH_EXAMPLE_REEL_BLUEPRINT.md)
> - **Official `12.5m x 6m` Court Camera Placement, Safety & Gear Settings** (iPhone 17 + Gimbal / GoPro / DSLR) -> [`references/03_COURT_CAMERA_PLACEMENT_AND_GEAR_GUIDE.md`](references/03_COURT_CAMERA_PLACEMENT_AND_GEAR_GUIDE.md)
> - **Nightly Zero-Touch Ingest, VFX Automation, QA & Delivery Pipeline** -> [`references/04_NIGHTLY_AUTOMATED_INGEST_AND_EDIT_PIPELINE.md`](references/04_NIGHTLY_AUTOMATED_INGEST_AND_EDIT_PIPELINE.md)
> - **Curated IG Sports-Events Reference Vault** (all 10 downloaded MP4s + URLs + Day mapping) -> [`references/05_CURATED_IG_SPORTS_REFERENCES.md`](references/05_CURATED_IG_SPORTS_REFERENCES.md)
> - **Master 17-Reference Router & Editing Bible (`UMR-01`..`UMR-17`)** -> [`references/06_USER_MASTER_16_REF_ROUTER.md`](references/06_USER_MASTER_16_REF_ROUTER.md)

### Mandatory Reference-Router & Flow-Extension Rule
1. **Route EVERY video first:** Explicitly assign one exact primary Reference ID (`UMR-01`–`UMR-17` or approved House Ref) from [`references/06_USER_MASTER_16_REF_ROUTER.md`](references/06_USER_MASTER_16_REF_ROUTER.md) before shooting or cutting.
2. **Follow the assigned reference meticulously:** Match literally every transition, effect, pacing beat, typography cue, color grade, and tactile SFX shape (keep exact reference audio unless explicitly asked to swap — e.g. clean-audio swap required on `UMR-17`).
3. **Live-watch with audio + contact sheets:** Always view the **actual rendered MP4 with frames + audio** via `read_file` AND verify contact sheets — NEVER rely on contact sheets alone!
4. **Google Flow shot-extension rule:** If any real `iPhone 17` / `GoPro` / `DSLR` shot is too short or missing, use **Google Flow** (`8787`/`8788`, `first_frame`-only) to generate or extend matching footage while keeping athlete **disabilities, wheelchairs, BC3 ramps, pointers, and faces 100% authentic and preserved**.
5. **Hard Brand & Safety Guardrail:** Always write `AMTZ CAMPUS | VISAKHAPATNAM` (ZERO `EXPO CITY`), keep zero middle dots `U+00B7` in `DIN Alternate Bold.ttf`, and hit `-14.0 ± 0.3 LUFS` / `TP <= -1.5 dBFS`.
> - **Machine-Readable 8-Day JSON Data** -> [`data/vizag_8day_plans.json`](data/vizag_8day_plans.json)
> - **Morning Infographic Generator** -> [`scripts/generate_daily_infographic.py`](scripts/generate_daily_infographic.py)
> - **Morning Email Dispatcher (`--dry-run` default)** -> [`scripts/send_morning_callsheet.py`](scripts/send_morning_callsheet.py)

---

## Section 1 - Non-Negotiable Event, Brand & Disability Ethics Laws

1. **Strict Venue Copy:** Always write **`AMTZ CAMPUS | VISAKHAPATNAM`** (or `AMTZ Campus, Visakhapatnam`). **NEVER write `EXPO CITY` anywhere** in graphics, captions, call-sheets, filenames, scripts, or emails.
2. **Official Identity:** **11th National Boccia Championships 2027** | **3-10 January 2027** | **Boccia Sports Federation of India (BSFI)** | `bocciaindia.com` | `@boccia_india`.
3. **Typography Glyph Safety:** Never use middle dot `U+00B7` inside `DIN Alternate Bold.ttf` (renders a tofu box). Always use strict ASCII `|` or `-`.
4. **Authentic Disability & Eye-Level Dignity:**
   - **DSLR Rule #1:** Shoot **seated portraits at athlete eye level** (kneel, crouch, or sit on a low stool at `~1.05m-1.20m` lens height). **NEVER tower downward** from standing height.
   - Preserve 100% authentic faces, glasses, postures, wheelchairs, BC3 ramps, pointers, and sports assistants ("rampers"). Never AI-warp, beautify, or erase assistive equipment.
   - Respect BC3 box rules: **never cross behind/into the athlete's throwing box** during a live end or obstruct the ramper's back-to-court sightline check or referee caliper calls.
5. **Natural Cinema Speed Envelope:** Live-action athlete movement stays strictly in **`0.60x-1.30x`** (except genuine `120fps` hero slow-motion releases/impacts and `<= 6-frame` transitional whips). Never play athlete releases at comedic `2x-5x` fast-forward.
6. **Zero Static Photos in Live Motion Slots:** Keep DSLR stills for dedicated **photo posts/carousels** (or explicit 3D memory-cloud photo montages), and keep Reels 100% live moving footage.
7. **Full-Quality Master Delivery:** Never compress/shrink finished MP4 masters to fit Gmail's 25 MB limit. Direct-attach only when the unmodified master is `<= 18 MB`; upload `> 18 MB` masters unmodified to **Google Drive** and email the link.
8. **Editing Style Fidelity Rule (Match User's Exact House Styles & Chosen References!):**
   - Camera placements (`G1–G8`, iPhone 17 + Gimbal, DSLR) stay locked to this guide, **but the EDITING STYLE must strictly match the exact reference reels & house styles the user sends and approves** — never freestyle generic/lazy template edits!
   - Core Approved Boccia House Editing Styles (always default to these or any **new exact reference URL** the user drops in that day, dissecting it frame-by-frame before cutting):
     - **Ref 4 (`DhFwwFyxM5D` / `17A` & `17E`)** — Voiceover-locked kinetic opener, odometer, 3-panel vertical triptych, **zero red borders**, crimson block & 3-step staircase wipe, vertical velocity whip, 3-strip horizontal slice, expanding 16:9 cinema shutter, DSLR capacitor charge whine (`1760->5250 Hz`), xenon flash `chk-POP!`, golden fireworks finale.
     - **Ref 1 (`DhcmLhEJYcW` / `14` & `Recap V4`)** — 28-screen true 3D pinhole floating video-wall cloud -> portal zoom-through -> rapid-fire beat montage -> golden sunset flag non-loop finale.
     - **Ref 2 (`DhEu_cMNBTo` / `15` & `Recap V6`)** — Stark Swiss B&W inversion strobe -> calligraphic script reveal -> `0->365 / 365 days` live-motion counter.
     - **Ref 3 (`Dha7KNVNqeS` / `16` & `Recap V5`)** — Native Apple Vision rotoscoped foreground champion + 3D depth-occluded orbiting memory dome w/ distance DOF bokeh + mechanical flip (`2026 -> 2027`).
     - **Pack 7 R2 Director's Cut (`DbVOO9PD7WD` / `07`, `08`, `Reel A`)** — 7-face eye-line-locked `2f` burst (`y=700`), 3-surface circular logo strobe, painted-on-vinyl court stencil, Hermite speed-ramps, ARRI halation, pure tactile foley.
     - **Pack 7 R3 Kodak 35mm (`DdgUc9ao2Fu` / `02`)** — Warm Portra 35mm 1-word kinetic minimalism + emotional breath.
     - **Hunted 3D WebGL (`18`)** — Remotion + Three.js video-mapped extruded `2027` monoliths, glossy bullet-time 3D Boccia smash, F1 light-rib tunnel, 3D forged gold medallion.
     - **Tough Example (`00_UserAttached_ChristAthletic2026_ToughRef.mp4`)** — Box `1-6` stencil countdown, `50/50` split double-exposure, planar-tracked B&W Taraflex ground logo, center-axis placard match-cut, 16f B&W strobe + center-spine dual logo wipe.
     - **Companion House Hits:** Reel C (`11` living video Collector Cards), Reel D (`12` IMAX `03-02-01` snap-open countdown), Reel E (`13` circle-to-circle reticle match-cuts), Exact Ref 1 (`Dc0ZP77sbyp` / `01`).
   - Whenever the user sends a **specific reference video** for a day's shoot, treat **that exact reel** as the locked editing bible for both the morning call-sheet shots AND the nightly edit (keeping its exact pacing, transitions, typography feel, SFX shape, and audio drop structure!).
9. **Companion Production Engine:** Pair this on-site shooting studio skill with **`boccia-video-making`** (`07_GITHUB_SKILL_REPO/boccia-video-making-skill/`) for the core Python/Swift/Remotion VFX templates, `sfx_dsp_toolkit.py`, `audit_broadcast_spec.py`, and bundled HD transparent logos.

---

## Section 2 - Quick Commands

### Generate Any Day's Morning 3D Keynote Call-Sheet PNG (`1080x1920 @ 2x Retina`)
```bash
python3 scripts/generate_daily_infographic.py --day 1 \
  --out "$BOCCIA_WORKSPACE/06_PROJECTS_AND_SCRIPTS/06_Vizag_Daily_Shoot_Studio/Day01_Morning_CallSheet_Infographic.png"

# Render all 8 days at once into an output folder:
python3 scripts/generate_daily_infographic.py --all \
  --out-dir "$BOCCIA_WORKSPACE/06_PROJECTS_AND_SCRIPTS/06_Vizag_Daily_Shoot_Studio/All_8_CallSheets_3D"
```

### Stage or Send Morning Call-Sheet Email (Safe `--dry-run` Default)
```bash
# Preview exact Gmail command, subject, body, and PNG path without sending:
python3 scripts/send_morning_callsheet.py --day 1 --to "YOUR_EMAIL@gmail.com" --dry-run

# Actually send ONLY after user confirms recipient and morning schedule:
python3 scripts/send_morning_callsheet.py --day 1 --to "YOUR_EMAIL@gmail.com" --send
```

### Adjust Live Match Times After Arrival in Visakhapatnam
On arrival (`Day 1: Jan 3`), when BSFI hands out exact court-by-court schedules/draws, simply update the `itinerary_slots` and `schedule_status` fields inside [`data/vizag_8day_plans.json`](data/vizag_8day_plans.json) and re-run `generate_daily_infographic.py --day X`. Every court marker, shot checklist, and timeline bar regenerates cleanly in < 2 seconds!

---

## Section 3 - Daily On-Site Field Workflow (At-a-Glance)

| Time Window | Owner | Exact Action |
|---|---|---|
| **06:30 IST** | **Agent (Auto)** | Runs `generate_daily_infographic.py --day X` + emails PNG call-sheet to creator's phone |
| **07:30 IST** | **Creator (5 min)** | Formats cards / checks `4K60` iPhone 17 ProRes/HEVC, `4K60`/`1080p120` GoPro, DSLR `1/1000s+` shutter, wipes lenses, syncs camera clocks! |
| **08:00-18:00 IST** | **Creator (On Court)** | Captures **Reel 1 + Reel 2** exact checklist shots (incl. clean plates, `3-5s` static tripod/locked lock-offs for masks!) + **1-2 DSLR Photo Carousels** using the day's court diagram |
| **18:30-19:30 IST** | **Creator (15 min)** | Offloads raw files into **`Vizag_2027_Raw/Day_XX/{iPhone17_Gimbal, GoPro, DSLR}/`** (plus optional `Notes.txt` for any star winners/scores/last-minute upsets) |
| **20:00-03:00 IST** | **Agent (Zero-Touch)** | Builds proxy sheets, logs winning shots, executes tough VFX transitions, mixes tactile physical SFX (`-14.0 LUFS`), **live-watches rendered MP4s with audio**, passes `audit_broadcast_spec.py`, selects & grades top DSLR carousel photos |
| **06:00 IST Next Day** | **Agent (Auto)** | Uploads full-quality masters (`>18 MB`) to Google Drive & emails **2 Finished Reels + DSLR Photo Picks** alongside the next morning's Call-Sheet! |

---

## Section 4 - The 3-Camera Golden Trio Cheat-Sheet

| Camera | Primary Role | Lock Settings | Key Rule on Court |
|---|---|---|---|
| **iPhone 17 + Gimbal** | Primary `9:16` cinema A-cam, match-cut anchor moves, speed-ramps, rotoscope heroes | `4K 60fps` (native `9:16`), switch to `1080p/4K 120fps` for release/impact slow-mo, `Action Mode OFF` on gimbal, `AE/AF Lock`, `WB 4800K-5200K` indoor locked | Shoot **clean 3s handles** before/after every whip & release; always film **upright `9:16`** (unless testing optional sideways reel) |
| **GoPro** | Fixed creative POVs & ultra-wide court geometry (never hand-held shaky fillers!) | `4K 60fps` (or `2.7K 120fps`), `Linear` (or `Wide/SuperView` for huddle/corner only), `HyperSmooth OFF` when locked on tripod, `ISO Max 800`, `WB 5000K` | Use **8 court-safe zones** (weighted mini-tripod/beanbag outside boundary lines, Velcro/clamp on overhead balcony rail, **safety tether mandatory!**) |
| **DSLR** | 1-2 daily editorial photo posts & carousels + crisp portrait textures | `RAW + JPEG`, `M` or `Tv` **`1/1000s+`** for ball release, **`70-200mm f/2.8`** (seated eye-level portraits + bokeh), **`24-70mm f/2.8`** (opening/podium/wides), `Auto ISO capped 6400`, `AI Servo/AF-C` | Always shoot **seated at athlete eye level**; capture 1 hero **ball-in-air**, 1 **eyes-locked focus**, 1 **coach/ramper bond**, 1 **court geometry wide** |

---

## Section 5 - Tough-VFX Field-Capture Mantra ("Shoot for the Mask!")

Whenever a day's Reel calls for a tough night-time VFX edit, **capture the 30-second helper plate right on court** — that single habit cuts hours of rotoscoping and turns good edits into Nike/Red Bull broadcast reels:

1. **Planar Court-Floor Logo Tracking** (*Day 1, Day 5*): Shoot **6-8s straight top-down (`90 deg`)** locked steady over a clean high-texture court line / Throwing Box number (`1-6`) / V-Line with strong visible corner tape intersections so night tracking locks at sub-pixel precision.
2. **Apple Vision Rotoscoping & Text Behind Athlete** (*Day 2, Day 4, Day 6, Day 7*): Frame hero athlete with **clean visual separation** against an uncluttered wall/dark arena curtain (`>= 2m` behind wheelchair) and hold steady `4s` — makes `VNGeneratePersonSegmentationRequest` mattes razor-sharp with zero edge bleed.
3. **50/50 Horizontal Split-Frame Double Exposure** (*Day 2, Day 3*): Film **2 matching locked-off shots** at the exact same lens height & angle (e.g., red ball & blue ball at throwing line, or athlete eyes & assistant hands), 5s each.
4. **Center-Axis Match-Cut Chains (`Box 1->6`, `State Placards`, `Medals`)** (*Day 1, Day 2, Day 7, Day 8*): Use the **iPhone `Grid` ON** and park the target object dead-center `(540, 960)` at identical screen width across every shot!
5. **Center-Spine Drone / Balcony Split-Logo Finale** (*Day 1, Day 8*): Film a **rock-solid 10-second static wide shot** from the AMTZ balcony/mezzanine looking symmetrically down the hall with clean breathing room across the upper-center third for the parting vertical logo wipe.

---

## Section 6 - Mandatory Nightly QA Gate (Never Skip!)

Before uploading or emailing ANY nightly Reel:
1. Run `audit_broadcast_spec.py` (`1080x1920`, `H.264 High`, `yuv420p`, `tv`, `bt709` x3, CFR, `+faststart`, `I = -14.0 ± 0.3 LUFS`, `TP <= -1.5 dBFS`, `|delta dur| <= 0.05s`).
2. **Live-watch the rendered MP4 end-to-end with frames + audio** via `read_file`.
3. Confirm: **ZERO `EXPO CITY`**, zero tofu boxes, zero clipped athlete heads/wheelchairs/ramps, zero garbled background signage, zero static photos inside motion slots, natural `0.60x-1.30x` speeds, frame-locked beat-sync, sculpted physical SFX (`-4 to -12 dB` under music), and decisive non-looping finale!
