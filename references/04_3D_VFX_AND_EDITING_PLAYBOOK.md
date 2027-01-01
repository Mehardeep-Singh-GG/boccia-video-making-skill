# 04 — 3D VFX, Editing Playbook & Complete Clip Cautions Table

Exact, battle-tested engineering recipes extracted from our production Python/Swift/Remotion/Three.js engines — **zero guesswork**.

---

## 1. True 3D Pinhole Perspective Floating Video Cloud (`Ref 1` & `Recap V4`)

*Source:* `templates/ref1_3d_video_cloud_template.py` (from `Ref1_3DVideoCloud/scene_config.py` & `render_ref1_3d.py`).

### Camera & Projection Math
- Canvas: `1080×1920`, `30 fps`, `CAM_FX = CAM_FY = 1220.0`, `CAM_CX = 540.0`, `CAM_CY = 960.0`.
- World coordinate system: **Y-up**, camera looks down **+Z**.
  ```python
  p_c = (R_cam.T @ (pts_world - cam_pos).T).T
  u = CAM_FX * (p_c[:, 0] / z) + CAM_CX
  v = CAM_CY - CAM_FY * (p_c[:, 1] / z)
  ```
- **Rotation order:** `R_cam = rot_z(roll) @ rot_x(pitch) @ rot_y(yaw)`.
- **Smooth fly-through + portal zoom-through:**
  - `t = 0..5.65s`: Gentle sinusoidal dolly (`cam_z: -2.20 -> +2.95`), subtle `cam_x` (`±0.19`), `cam_y` (`±0.14`), `yaw` (`±2.3°`), `pitch` (`±1.5°`), `roll` (`±0.75°`).
  - `t = 5.65..6.967s`: Smoothstep-damped lateral/rotation return to `0`, while `cam_z` accelerates (`0.28u + 0.72u^2.55`) toward `HERO_Z - 1.22` (`HERO_Z=8.40`, `HERO_W=1.82`, `HERO_H=2.28`), filling `100%` of `1080×1920` cleanly!
- **Clear Central Corridor Rule:** Keep `|x| < 1.20` and `|y| < 1.50` completely clear for `z < HERO_Z` so the center hero portal stays 100% unobstructed.
- **Anti-Aliased Compositing:** Painter's Z-sort (farthest first), `cv2.warpPerspective` into tight ROI, `2×` supersampled `cv2.fillConvexPoly` alpha mask (`LINE_AA`), ambient shadow (`sh_alpha=0.34`, offset `+6, +10`, blur `σ=8`), depth atmospheric haze (`clip((z-7.8)/14, 0, 0.14)`), and **signature white flash pop-in** `flash = exp(-age * 13.5)` for `age < 0.45s`!
- **Wide `16:9` Clip Safety (`wide_cinema_fit`):** Never chop faces off wide `16:9` squad/podium clips inside `9:16` rapid cuts! Place the unclipped full-width `16:9` frame vertically centered over a darkened (`×0.42`) `GaussianBlur(σ=28)` full-bleed motion copy with a `6 px` vertical feather ramp.
- **V4 Grand Edition 3D `2026 recap` Monument:** Insert a 3D-extruded Didot `2026` + Snell Roundhand gold `recap` directly into the Z-buffer (`z = 4.6`, visible `f000–f102`) so distant cards physically pass *behind* the letters while foreground cards fly *in front*. Pair with a floodlit dark emerald court (`Dark_Stadium_Lights_Emerald_Court_V1.mp4`) background and a stadium drone + 3D forged gold medallion finale (`f396` `38 Hz` sub-bass boom)!

---

## 2. Apple Vision Rotoscoping & 3-Plane 3D Depth-Occluded Orbit (`Ref 3` & `Recap V5`)

*Source:* `scripts/apple_vision_segment.swift` + `templates/ref3_3d_depth_orbit_template.py`.

### Step 1 — Native macOS Person Segmentation (`.accurate`)
```bash
swiftc -O scripts/apple_vision_segment.swift -o /tmp/person_seg
# Extract hero frames to hero_raw/, run segmentation, encode lossless matte MKV
/tmp/person_seg hero_raw hero_masks
ffmpeg -y -framerate 30 -i hero_masks/f_%04d.png -c:v ffv1 -pix_fmt gray hero_matte.mkv
```
- **Matte Hygiene (`clean_matte`):** Keep connected components `>= max(2500, 8% of max area)`, dilate `19×19` ellipse, morphological close `21×21` + flood-fill interior holes on lower half (preserves wheelchair spokes/cushions cleanly!), clip `[0.06..0.94] -> [0..1]`, feather `σ=0.80`.
- **Nearest-Frame Sampling Rule:** On rotoscoped hero plates, sample strictly **nearest frame** (zero linear frame blending) to avoid double-edge ghosting!

### Step 2 — 3-Plane Depth Architecture & Optical Polish
- **Plane 0 (Backplate):** Dim (`0.44`) & subtly blur (`σ=6.2`) ONLY during dense orbit (`0.3–13.5s`); cross-dissolve into golden sunset Indian Flag (`×0.72`, `σ=4.2`) at `18.25–19.95s`.
- **Plane 1 (Mid/Far Memory Dome):** `FOCAL=1120.0`, `WORLD_SCALE=0.78`, cards drift toward camera (`dz = 0.22–0.36`), yaw `-atan2(wx, z) * 0.54`, pitch `atan2(wy, z) * 0.24`. **Distance-based Gaussian DOF bokeh:** `focus_dist = 2.55`; near cards blur `(2.55 - z - 0.35) * 4.6`, far cards blur `(z - 2.55 - 0.45) * 2.5` (clamped `<= 10.0`). Spill dreamy edge ambient glow using `mean(img[::8, ::8])`.
- **Plane 2 (Rotoscoped Hero):**
  - `0.19–0.30s`: Signature **pure-white silhouette flash** over empty court.
  - `0.96–1.14s`: Signature **electric cyan/mint negative shutter flash** (`B=inv*0.96+38`, `G=inv*1.02+44`, `R=inv*0.72+12`).
  - **Ambient Rim Light-Wrap (`0.35–15.6s`):** `rim = clip(blur(mt, 9) - mt * 0.72, 0, 1) * 0.46`; bleed `blur(canvas, 12)` into hero edges so glowing cards wrap physically around athlete shoulders!
  - **Inner Backlit Gold Rim (`>= 18.25s`):** `inner_rim = clip(mt - erode(mt, 7x7), 0, 1) * 0.36 * flag_mix` — zero outer ghosting!
- **Plane 2.5 (Foreground Edge Bokeh Flyers):** Cards with `is_fg=True` and `z < 1.55` draw **in front of** the hero at outer corners.
- **Plane 3 (Typography):** Chunky `Arial Black` `2026 -> 2027` vertical slot-roll flip with vertical motion-blur kernel (`k = 1 + sin(p*π)*20`) + `Snell Roundhand` *"Thank you"* / *"Hello"*. Shift `year_cy` cleanly from `1235 -> 1528 -> 1230` to avoid overlapping gold medals OR bottom lockup!

---

## 3. GPU Remotion + Three.js WebGL (`Reel 18` & `3D India Map V5`)

*Source:* `06_PROJECTS_AND_SCRIPTS/04_NewYear2027_Reels/Ref5_Hunted3D_Master/` and `06_PROJECTS_AND_SCRIPTS/03_India_Map_3D_Reel/`.

### Core Technical Recipes
1. **True Vector `Impact.ttf` -> Three.js Bezier JSON:** Use `fontTools` (`BasePen` converting quadratic curves to Three.js `m / l / q` ops) so `ExtrudeGeometry` renders razor-sharp beveled 3D numerals (`depth=0.56–0.58`, `bevelThickness=0.055`, `bevelSegments=5`, `curveSegments=16`).
2. **Video-Mapped 3D Digit Front Faces (FIFA 2026 Style):** Run `normalizeGlyphFrontUVs(geom)` (`u = (x - minX)/dx`, `v = (y - minY)/dy`) and load frame-exact JPEG sequences via a deterministic `useSeqTexture` hook wrapped in Remotion `delayRender` / `continueRender` (forcing **2×** `gl.render(scene, camera)` flushes before continuing so Chromium never captures a blank/stale frame!).
3. **Stadium Softbox `PMREMGenerator` Environment Map:** Build an offscreen `envScene` (`#07080B`) with massive **front** studio softbox planes (`18×9` @ `z=9.5`, intensity `3.4`), crisp diagonal specular blades (`5.8`), back-left crimson rim (`#FF2B42`, `4.8`), and back-right cobalt rim (`#1E72FF`, `4.8`). Without front softboxes, flat metallic gold/platinum faces render pure black!
4. **True Vertex-Pillowed 12-Panel Stitched Boccia Sphere:**
   - Start with `SphereGeometry(r, 64, 48)` + 12 normalized icosahedron vertex centers (`[0, ±1, φ]` cyclic).
   - `seamDist = acos(d2) - acos(d1)`; `rMod = r * (0.986 + 0.018 * tanh(seamDist/0.14) - 0.024 * exp(-(seamDist/0.032)^2))`.
   - Recompute vertex normals + pair with procedural 512×512 pebble-grain leather `CanvasTexture` & dashed hand-stitch `bumpMap` + `MeshPhysicalMaterial(roughness=0.32, clearcoat=0.48)`.
5. **3D India Map FPV Spline (`India_Map_3D_Reel` V5):**
   - Native **`60 fps`** (`1656 frames = 27.60s`), `CatmullRomCurve3` (`catmullrom`, tension `0.45`) threading all **23 enlisted states** at `z=0.73` cleanly above raised `z=0.48` extruded state towers.
   - 8 flanking dark-gold athlete monoliths offset strictly `±1.10–1.12` laterally (`yaw=±0.18`) so none block the rolling ball or clip off `9:16`.
   - Ends with spiral climb -> crash-dive onto Vizag court -> `145°` Matrix bullet-time collision on exact vocal peak -> living 3D BSFI finale!

---

## 4. R2 Director's Cut Signature VFX (`08_Reel2` & `Reel A`)

*Source:* `templates/r2_directors_cut_template.py`.

1. **Monotone Hermite Speed-Ramps (`sample_piecewise_pchip`):** Fritsch-Carlson tangent interpolation over `(u, t_sec)` knots with sub-frame linear cross-blending — strictly clamps effective speed inside `0.55x–1.35x` (never chipmunk!).
2. **Target-Lock Optical Viewfinder HUD (`f88–f100`, 2f/face):** Corner brackets `[x=290..790, y=540..860]`, `44 px` arm, `2 px` stroke (`white` + cyan accent tips), outer horizontal eye-line ticks at `y=700`, bottom-left `DIN Alternate Bold 26 px` micro-pill (`x=68, y=1616`, `4 px` cyan left bar), plus `±3 px` RGB micro-fringe on ONLY the 1st frame of each cut!
3. **3-Surface Pixel-Locked Circular Logo Strobe (`f22–f27`):** `CX=540, CY=920, D=500` exact lock across 2f each: (1) Royal-Navy wall w/ tiled mini emblems -> (2) Off-white banner w/ full-color circular crest -> (3) Charcoal-obsidian stadium sign w/ white crest.
4. **Painted-on-Vinyl Dutch-Angle Court Stencil (`f146–f168`):** Generate `2600×2600` PVC Taraflex court master with pebble noise, roll seam lines, diagonal caster micro-scuffs, and spray-feathered white tape/logo. Multiply unified vinyl micro-texture **across both blue floor AND painted white letters** (`~82%` punch-through), tilt `-38°`, and sweep an animated diagonal arena softbox reflection sheen!
5. **ARRI Optical Highlight Halation:** Threshold luma `>= 225`, quarter-res Gaussian blur (`R σ=11, G σ=8, B σ=7` -> warm film-base scatter + cyan LED fringe), screen-blend at `0.18`.
6. **Subwoofer Bass-Hit Lens Breathes:** Scale `1.045 -> 1.000` over 3 frames on exact kick drops (`f32, f102, f135, f179`).
7. **2-Frame Signature Transitions:** Cyan vertical anamorphic light burns (`f06, f28, f340`), dark pillar wipe (`f50`), `-38°` directional blue whip-pan (`f144`).

---

## 5. Ref 4 Season-End Kinetics, Split Wipes & Fireworks (`17`–`17E` & `V7`)

- **Edge-to-Edge Hygiene:** Remove ALL red/CapCut UI borders — full `1080×1920` edge-to-edge cinema.
- **Kinetic Opener Word Grid (`17E`, locked to clean VO +`0.05s`):**
  - Left column (`x=144`): `and` (`f13`), `with` (`f27`), `that` (`f41`)
  - Center: `The` (`f52`), split-flap **odometer** (`f58..f81`, locks **`2026`** @ `f81`!), `season` (`f84`)
  - Right column / Triptych: `comes` (`f120`), `to` (`f131`), `an` (`f135`), `end` (`f140`) over 3 staggered vertical athlete panels.
- **Ivory Flash Cuts:** 2-frame `#F0EEE1` (exact sampled Ref 4 warm ivory!) flashes paired with xenon `chk-POP!` SFX.
- **Crimson Block & 3-Step Staircase Wipes (`f183–f212`):** Synced to *"Good night."* sub-drop -> rising staircase clicks -> vertical velocity whip slamming into Chorus 1 drop (`f213 = 7.100s`).
- **3-Strip Horizontal Slice (`f303–f318`):** 3 horizontal live strips sliding in opposite directions to lock onto medal hero shot.
- **Expanding 16:9 Cinema Shutter (`f360–f490`):** 6 unclipped wide `16:9` real 2026 clips pulsing outward while the **`1760→5250 Hz` capacitor whine** rises straight into `f491` xenon flash -> Pilsen Gold #1 vertical climax!
- **Ballistic Fireworks Engine (`f753+`):** 5 staggered aerial bursts (center crown `sz=1.15`, left/right `0.92–0.95`, secondary high shimmers `0.72–0.75`) over dark golden-hour flag finale with gravity-curved glowing particle trails matched frame-for-frame to launch whistles & mortar booms.

---

## 6. Editorial Split (`Reel C`), IMAX (`Reel D`) & Circle Match-Cut (`Reel E`)

- **Reel C (`Born To Shine`, `90 BPM`):** Alternating `#0A1120` Navy / `#F7F3EA` Ivory magazine split-screens, giant **`2027` live-video knockout** mask, and **living moving-video Champion Collector Cards** (never static photos!) sliding in with damped spring physics (`damping=6.2, freq=11.0`).
- **Reel D (`Still Rollin`, `94 BPM`):** Tightening `2.39:1` obsidian IMAX letterbox bars during `3 -> 2 -> 1` countdown, **snapping explosively open to full `1080×1920`** on exact kick drop (`3.88s`)!
- **Reel E (`Tauba Tauba`):** Pixel-locked **`(540, 960)` optical circle-to-circle geometric match-cuts** (ball -> wheel -> medal -> Jack -> badge disc) with radial iris transitions, matte cobalt velvet finale (`#0B1E45 -> #061128`), and 42 drifting gold bokeh motes.

---

## 7. Complete Clip Cautions, Trim & Crop Reference Table

**ALWAYS check this table before referencing any clip!**

| Clip Filename | Status | Mandatory Trim / Crop / Rule |
|---|---|---|
| `Sandhya_Bhumij_Gold_Podium_PushIn.mp4` | **BANNED** | Garbled AI text burned on podium backdrop! Use `gal_097_gallery_1789877760_3464.webp` (photo) or `R2V3_Gold_Silver_Bronze_Boccia_Medals.mp4` |
| `Kodak35mm_Through_Wheel_Spokes_White_Jack_CropL10.mp4` | **CROP** | Remove border: `crop=(0.11, 0.0, 0.94, 1.0)` (FFmpeg: `crop=608:1081:76:42`) — left `>= 10%`, right `>= 5%`! |
| `Sunlit_Kodak_Boccia_Court_Glide_CropLR8.mp4` | **CROP** | Remove Kodak sprocket border: `crop=(0.09, 0.0, 0.91, 1.0)` (crop `>= 8%` left & right!) |
| `DarkArena_Aluminum_Ramp_Hits_White_Jack_TrimBefore185s.mp4` | **TRIM** | Strictly `0.10s -> 1.78s` (artifact after `1.85s`!) |
| `Jatin_Kushwah_BC4_Seated_And_CloseUp.mp4` | **SPLIT** | Internal shot cut ~`1.7s`! Use `0.02–1.50s` (seated) **OR** `2.05–3.90s` (close-up), never both across the cut! |
| `Vyom_Pawa_BC2_Blue_Ball_Release.mp4` | **SPLIT** | Internal shot cut ~`1.7s`! Use `0.05–1.50s` (release) **OR** `2.00–3.90s` (rolling ball), never straddle `1.7s`! |
| `Boccia_Jatin_Kushwah_BC4_Throw_Dynamic.mp4` | **TRIM** | Clean window `0.08–1.52s` |
| `Boccia_Ajeya_Raj_INDIA2307_Ramp_TwoAngle.mp4` | **TRIM** | Internal angle cut ~`1.9s` — keep `0.10–1.85s` (or prefer unbroken `Ajeya_Raj_INDIA2307_Ramp_Unbroken_PushIn.mp4`!) |
| `R2V3_ThroughPillar_BlueCourt_Throw.mp4` | **TRIM** | Clean window `0.05–1.98s` |
| `R2V3_Hero_GoldMedal_BallToss_Turn_Closer.mp4` | **TRIM** | Best front hero toss window `0.20–2.40s` |
| `Team_India_Pairs_Emerald_Arena_PushIn.mp4` | **CROP** | Zoom inside `crop=(0.09, 0.21, 0.90, 0.99)` to frame athletes tighter (~`1.24x`) |
| `Pilsen2026_TeamIndia_Placard_BlueCourt_16x9.mp4` | **TRIM** | Keep `0.00–1.80s` (crisp `INDIA` placard, `16:9` -> use `wide_cinema_fit` in `9:16`!) |
| `Pilsen2026_GoldPodium_IndianFlag_16x9.mp4` | **TRIM** | Best window `1.65–3.95s` (`wide_cinema_fit` in `9:16`!) |
| `All 16:9 clips in 07_Real_2026_*` | **FIT** | Always use `wide_cinema_fit` (unclipped width over dimmed blurred bg) — NEVER blind center-crop heads off group podium shots! |
| `amtz9_day1_hall.mp4`, `semifinal_a/b`, `day4_action`, `day6_podium` | **CROP** | Crop out old 2024–25 top corner bug: `crop=(0.04, 0.17, 0.84, 0.96)` (boost sat `×1.12–1.14`, contrast `×1.09–1.10` to match Flow clarity!) |
| `expocity_amtz_150days.mp4` | **TRIM** | Clean exterior drone `132.15–134.4s`; clean Indian Flag `137.4–139.3s` |
| `Golden_Sunset_Indian_National_Flag_24Spoke.mp4` | **TRIM** | Best billow `0.45–3.95s`; shift vertical pan slightly (`dy=+72`) so Ashoka Chakra clears center typography! |
| `Kodak35mm_Crimson_Ball_Floating_Teal_Sky.mp4` | **TRIM** | Best sky apex `0.80–3.95s`; in R3 use `1.15–2.40s` rising -> `2.50s` apex hit -> `2.50–3.08s` slow-mo hang! |
