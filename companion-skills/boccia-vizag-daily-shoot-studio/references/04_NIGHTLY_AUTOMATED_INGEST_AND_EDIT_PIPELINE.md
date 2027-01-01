# 04 - Nightly Zero-Touch Ingest, Tough-VFX Execution & Delivery Pipeline

The creator lands back at the hotel late every evening, spends **15 minutes offloading cards**, and **goes straight to sleep**. The agent handles 100% of logging, selecting, tough VFX, audio mastering, live-watch MP4 QA, Google Drive upload, and delivery email before morning!

---

## 1. Exact Daily Hybrid Split Workflow (`Phone → Drive` · `GoPro & DSLR → Laptop`)

- **iPhone 17 + Gimbal (Phone Clips ONLY) → Google Drive** (`Boccia_India_Video_Studio_2027/06_VIZAG_2027_DAILY_DROP/Day_XX_.../iPhone17_Gimbal/`)
- **GoPro + DSLR Photos (SD Cards) → Laptop Only** (`Vizag_2027_Raw/Day_XX_.../{GoPro, DSLR_Photos}/`)

```text
LAPTOP (SD Card Dumps — Fast, Zero Cloud Wait):
Vizag_2027_Raw/
  Day_01_Jan03_Arrivals_Classification/
    GoPro/                # Plug microSD into Mac & drag GX01*.MP4 straight here
    DSLR_Photos/          # Plug SD card into Mac & drag RAW/JPEG selects here
    iPhone17_Gimbal/      # Optional AirDrop fallback if hotel Wi-Fi is slow
    Notes_And_Scores.txt  # Optional 30s memo: star winners, scores, preferred reference
  Day_02_Jan04_Opening_Ceremony_Practice/ ... Day_08_Jan10_Finals_Closing_Ceremony/

GOOGLE DRIVE (Phone Clips Only — Hotel Wi-Fi):
Boccia_India_Video_Studio_2027/06_VIZAG_2027_DAILY_DROP/
  Day_01_Jan03_Arrivals_Classification/
    iPhone17_Gimbal/      # Select today's 4K60 / 120fps vertical clips -> Save to Drive
```

**Fast Nightly Rule:** Never send videos through WhatsApp (it crushes 4K & strips 60/120fps). Leave heavy GoPro 4K60 & DSLR RAWs locally on the laptop; sync only iPhone 17 clips via Google Drive!

---

## 2. Nightly 7-Stage Zero-Touch Agent Pipeline

### Stage 1 - Auto-Probe & Proxy Catalog (`~5 min`)
- **Pull phone clips from Drive** (`06_VIZAG_2027_DAILY_DROP/Day_XX_.../iPhone17_Gimbal/`) into local `Vizag_2027_Raw/Day_XX_.../iPhone17_Gimbal/` via `gdrive readonly download` (skip if already AirDropped).
- **Read GoPro & DSLR directly from local laptop** (`Vizag_2027_Raw/Day_XX_.../{GoPro, DSLR_Photos}/`).
- **Google Flow Safety Net:** If any routed shot is too short or missing on court, generate/extend matching B-roll via **Google Flow** (`8787`/`8788`), keeping athlete disabilities, wheelchairs, ramps, and faces 100% authentic and preserved!
- Extract `ffprobe` metadata per clip: duration, `width x height`, `r_frame_rate` (`60/120/30`), orientation/rotation tags, creation timestamp, audio peak dB.
- Auto-flag clips with **vertical `9:16` vs landscape `16:9`**, **`120fps` slow-mo candidates**, and **static/tripod lock-offs** (low inter-frame optical flow = ideal VFX plates for masks, Box `1-6`, planar ground tracking, and balcony finale!).
- Generate **timestamped visual contact sheets** (`3x4` / `6x4` JPG grids) so the agent actually *sees* every clip before picking hero shots!

### Stage 2 - Shot Scoring & Reference-Slot Mapping (`~10 min`)
- Load that day's target JSON (`data/vizag_8day_plans.json` -> `days[d-1]`).
- Match raw clips directly to **Reel 1** and **Reel 2** numbered shot slots using visual inspection via `read_file`:
  - Check **focus sharpness**, **zero clipped heads/wheelchairs**, **zero garbled background text**, **eye-level dignity**, **exact BC class match**, and **natural emotion**.
  - Pull exact athlete names/states from `Notes.txt` or `boccia-video-making/references/01_BRAND_CLIENT_AND_ATHLETE_BIBLE.md` — **never guess an athlete's name or medal count!**
- Select the **top 7-10 crispest DSLR frames** for the daily photo carousel (check Eye-AF sharpness + diverse framing + authentic emotion).

### Stage 3 - Tough-VFX Execution (Zero Lazy Cuts!)
Execute that day's specific tough VFX blueprint using companion scripts in `boccia-video-making-skill/`:

| Tough VFX Move | Days Used | Exact Execution Engine |
|---|---|---|
| **B&W Freeze -> Sky Ball Toss Color Bloom (`B[O]CCIA LOADING`)** | Day 1 (`R01`) | Track leather ball center (`cv2` HSV red mask) -> sweep circular/vertical desaturation wipe from ball apex downward -> replace `"O"` glyph with masked ball PNG! |
| **Planar Court-Floor Ground Logo Track (`Multiply` Grit)** | Day 1 (`R02`), Day 5 (`R09`) | `cv2.findTransformECC` / homography lock on Taraflex tape corners -> high-contrast B&W + `6%` grain -> composite white BSFI/event stencil w/ `82%` floor texture punch-through! |
| **Box `6->5->4->3->2->1` Stencil Match-Cut + Tunnel Warp** | Day 1 (`R02`) | Center-align digits `(540, 960)` at locked scale -> `2-3f` holds + radial zoom blur (`k=12`) -> barrel distortion (`k1=-0.14`) ramp! |
| **Center-Axis State Placard Match-Cut** | Day 2 (`R03`) | Affine-align placard corners across 6-10 states -> crisp `8-10f` hard cuts + foreground flag wipe! |
| **Teal/Amber `ROYALTY` / `HAI TO!` Rotoscoped Behind-Athlete Type** | Day 2 (`R04`), Day 4 (`R07`), Day 6 (`R11`) | Native macOS `VNGeneratePersonSegmentationRequest` (`.accurate`) via `apple_vision_segment.swift` -> composite matte **over** massive typography -> nearest-frame sampling (zero double-ghosting!). |
| **`50/50` Horizontal Split-Frame Double Exposure** | Day 3 (`R05`) | Hard `0px` horizontal mask at `y=960` (top shifted `dx=+48px`), 2f negative cyan/B&W flash on ball impact! |
| **5-Band Stacked Live-Video Split Typography** | Day 3 (`R06`) | 5x `1080x384` live strips snapping in on beats (`BC1..INDIA`) -> slams full-frame `1080x1920`! |
| **GoPro Floor-Up Circular Team Huddle Spin-Zoom** | Day 7 (`R13`) | Radial zoom-spin transition centered at `(540, 960)` straight into multi-panel court whips! |
| **3D Pinhole Floating Match Cloud -> Portal Zoom** | Day 7 (`R14`) | `cv2.warpPerspective` 28-32 Z-sorted cards + white flash pop-in + quintic zoom-through center hero! |
| **Apple Vision 3D Depth Orbit + 7-Face Eye-Line Gun** | Day 5 (`R10`) | 2f eye-line-locked faces (`y=700`) + target-lock HUD + 25+ orbiting action cards behind hero w/ DOF bokeh & rim light-wrap! |
| **16-Frame B&W Climax Strobe + Center-Spine Drone Logo Wipe** | Day 8 (`R15`) | 16x `2f` grainy B&W flashback strobes -> locked balcony wide w/ `x=540` vertical white spine parting BSFI crest LEFT & `AMTZ CAMPUS | VISAKHAPATNAM` RIGHT -> credit swap! |

### Stage 4 - Sculpted Physical SFX & 2-Pass EBU R128 Audio Master
- Use `sfx_dsp_toolkit.py` (`boccia-video-making-skill/scripts/`).
- Mix tactile, dry-sculpted physical SFX tucked **`-4 to -12 dB`** below music peaks:
  - Leather Boccia ball knocks (`58 + 90*e^(-t/0.025) Hz` + leather slap + micro-scatters)
  - DSLR mechanical leaf-shutter clicks across rapid countdown/face cuts
  - Odometer ratchets, `1/f` zip-whips, capacitor charge whine (`1760->5250 Hz`), sub-bass booms (`58->32 Hz`)
- **Zero cheesy synth chimes, zero arcade beeps, zero AI-slop risers!**
- Master strictly via **2-pass FFmpeg `loudnorm`**:
  - Target: **`I = -14.0 ± 0.3 LUFS`**, **`TP <= -1.5 dBFS`** (pass `TP=-2.0` + `alimiter=limit=-1.7dB` to account for AAC encode overshoot), **`48 kHz Stereo`**, **`AAC 192 kbps`**, **`0.000s` A/V drift**.

### Stage 5 - Broadcast Spec Audit + MANDATORY Live-Watch MP4 & Audio QA
1. Run `python3 audit_broadcast_spec.py out/DayXX_R1.mp4` and `out/DayXX_R2.mp4`:
   - Must PASS: `1080x1920`, `H.264 High`, `yuv420p`, `tv`, **`bt709` x3**, CFR (`24/25/30/60`), `+faststart` (`moov` before `mdat`), `-14.0 LUFS`, `TP <= -1.5 dBFS`.
2. **LIVE-WATCH both finished MP4s end-to-end with frames + audio** via `read_file` (`ContentLayers: ["frames", "audio"]`, split >30s videos into two passes).
3. Verify the **12-Point Ruthless Audit Checklist**: ZERO `EXPO CITY`, zero tofu boxes, zero clipped heads/wheelchairs/ramps, authentic disabilities intact, zero foreign logos/garbled wall text, zero static photos in live motion slots, `0.60x-1.30x` natural speeds, crisp beat-sync, sculpted physical SFX clean, text contrast `>= 7:1` inside IG safe zone (`y=160..1680`), grand non-looping ending, full technical PASS!
4. **Fix & re-render ANY defect before morning delivery** — never ship a half-baked night cut!

### Stage 6 - Full-Quality Google Drive Upload & Delivery Email (Rule Enforced!)
- **NEVER compress/re-encode/shrink bitrate to fit Gmail's 25 MB limit!**
- If unmodified master `<= 18 MB` -> may attach directly via `gmail mutate send-with-attachment`.
- If unmodified master `> 18 MB` -> upload **full-quality master** to Google Drive folder **`Boccia_Vizag_2027_Finals/Day_XX/`**, set clean view/download access for recipient, and email the **Drive links** alongside:
  - Curated **DSLR photo post selects** (`01_Slide_Hero.jpg` .. `08_Slide_Close.jpg`, graded cleanly)
  - Copy-paste **Instagram caption + athlete/state tags + hashtags** (`#BocciaIndia #11thNationalBoccia #AMTZVisakhapatnam #ParaSportIndia`, **zero `EXPO CITY`!**)
  - **Next Morning's Infographic Call-Sheet PNG** attached (`Day_{X+1}_Morning_CallSheet_Infographic.png`)!

### Stage 7 - Backup & Card Safety Log
- Write a concise `Day_XX_Nightly_Report.md` logging every raw file ingested, exact clips selected for `R1`/`R2`/Carousel, LUFS/TP QA scores, and Drive links — **so creator confirms backup before wiping SD/microSD cards at breakfast.**
