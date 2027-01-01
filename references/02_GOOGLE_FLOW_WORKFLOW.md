# 02 — Dual-Account Google Flow (`8787` / `8788`) & NB3 Workflow

Complete operational manual for generating 100% disability-authentic, zero-watermark, cinema-grade live-action Boccia footage using **Google Flow (`flow.google.com`)** via `flow-mcp` and internal **Nano Banana 3 (NB3)** keyframes.

---

## 1. Architecture & Installation (macOS TCC Rule)

- **CRITICAL:** Clone and build `flow-mcp` **outside** `~/Downloads`, `~/Documents`, and `~/Desktop` (e.g., `/Users/<user>/flow-mcp`) to avoid macOS TCC `EPERM` blocks!
- **Entrypoints:**
  - MCP stdio server: `<FLOW_MCP_ROOT>/dist/index.js`
  - First-time manual Google sign-in helper: `cd <FLOW_MCP_ROOT> && npm run login`
  - Standalone Studio HTTP API: `cd <FLOW_MCP_ROOT> && node dist/studio.js`
- **Default generated output dir:** `~/flow-mcp-out/<project>/` (overridable via `FLOW_MCP_OUTPUT`).

---

## 2. Single & Dual-Account Parallel Isolation

Run **two isolated Google Flow accounts simultaneously** to double throughput with zero session collision:

| Setting | Account 1 (Primary) | Account 2 (Parallel / Achieve Graphics) |
|---|---|---|
| **Local HTTP Port** | `http://127.0.0.1:8787` | `http://127.0.0.1:8788` |
| **Home Dir (`FLOW_MCP_HOME`)** | `~/.flow-mcp` | `~/.flow-mcp-2` |
| **CDP Port (`FLOW_MCP_CDP_PORT`)** | `9333` | `9334` |
| **Chrome Profile** | `~/.flow-mcp/chrome-profile` | `~/.flow-mcp-2/chrome-profile` |
| **Local API Token** | `~/.flow-mcp/token` | `~/.flow-mcp-2/token` |

- Always launch Account 2 in a **standard visible Chrome window** (never `--headless`, because Flow UI/auth reject headless contexts).
- **Port-Affinity Rule:** Always call `/api/wait`, `/api/retry`, and `/api/download` on the **exact same port (`8787` or `8788`)** that queued the job!
- **Never collide in one queue:** Multiple subagents MUST either coordinate separate ports (`8787` vs. `8788`) or pre-allocate clip pools before rendering.

### First-Time Login
1. Run `npm run login` (or launch Chrome pointed at `~/.flow-mcp-2/chrome-profile`).
2. Sign in **by hand** inside the dedicated Chrome window, open or create a Flow project, and **leave the Chrome window open**. Never automate credentials or bypass checks.

---

## 3. Exact Local HTTP API Usage (`curl` / Python)

Always read the runtime token from `~/.flow-mcp/token` (or `~/.flow-mcp-2/token`) — **never hardcode or commit tokens!**

### Check Health & Credits First (Mandatory)
```bash
# Quick health check (no auth token required)
curl -s http://127.0.0.1:8787/api/health
curl -s http://127.0.0.1:8788/api/health

# Detailed status & remaining credit balance
TOKEN=$(cat ~/.flow-mcp/token)
curl -s -X POST http://127.0.0.1:8787/api/status \
  -H "content-type: application/json" \
  -H "x-flow-token: $TOKEN" \
  -d '{"detailed":true}'
```

### Queue a Batch of Video Scenes (Example Payload)
```bash
TOKEN=$(cat ~/.flow-mcp/token)
curl -s -X POST http://127.0.0.1:8787/api/generate \
  -H "content-type: application/json" \
  -H "x-flow-token: $TOKEN" \
  -d '{
    "project": "Boccia_Batch_Example",
    "max_credits": 24,
    "scenes": [
      {
        "type": "video",
        "model": "omni-1.2-flash",
        "aspect_ratio": "9:16",
        "resolution": "720p",
        "duration": 4,
        "on_screen_text": false,
        "first_frame": "/tmp/baseline_keyframe_01.jpg",
        "prompt": "Slow 85mm telephoto push-in..."
      }
    ]
  }'
```

### Polling Pattern
- Any response returning `"still_working": true` with a `"task_id"` MUST be polled via `/api/wait` (`timeout_seconds: 40`) until `"finished": true` — **never re-issue `/api/generate`** (that risks double-charging credits!).
- Key API endpoints matching MCP tools: `status`, `generate`, `wait`, `cancel`, `retry`, `assets`, `download`, `character`, `characters`, `character_edit`, `new_project`, `extend`, `continue_shot`, `assemble`, `transcribe`, `captions`, `narrate`, `voices`, `techniques`, `presenter`, `trash`.

---

## 4. NB3 Keyframes & `first_frame`-Only Rule

### Parallel NB3 Keyframe Strategy
- Flow's image queue takes `~45–70s` per image. Whenever Flow is busy generating videos (or when iterating rapidly on stills), generate keyframes in parallel using the internal **`image-generator` (Nano Banana / NB3)** subagent from real reference photos!
- Save approved keyframes, visually inspect every single one via `read_file`, then feed them straight to Flow as `first_frame` — reserving Flow's browser strictly for **video generation**.
- When Flow is idle and Flow-native `asset:<Name>` reusable characters or `reference_previous` chaining are needed, use `type: "image"` (`Nano Banana 3`, **0 credits**, max 3 reference photos).

### MANDATORY `first_frame`-Only Rule
> **NEVER combine `first_frame` and `reference_images` in the same Flow video scene!** Flow's composer accepts **either** `first_frame`/`last_frame` **or** `reference_images`, never both. For controlled motion from an approved keyframe, pass `first_frame` **only**, and repeat the full athlete/wheelchair/ramp/venue description inside `prompt`.

### Credit Budgeting Table

| Model / Type | Cost | Typical Use |
|---|---|---|
| `Nano Banana 3` (image) | **0 credits** | Still plates, outpainted keyframes, locked-off architectural frames |
| `Omni 1.2 Flash` (720p, `<= 10s`) | **3 credits / sec** (`4s = 12 cr`, `8s = 24 cr`, `10s = 30 cr`) | Primary live-action Boccia cinema clips (best fidelity/cost ratio) |
| `Omni 1.2 Flash` (720p, `> 10s`) | **6 credits / sec** (`15s = 60 cr`) | Extended continuous tracking takes |
| `Omni 1.2 Flash` (360p) | **1 credit / sec** | Rough motion blocking tests only (never final masters) |
| `Veo 3.1 - Lite` (`4/6/8s`) | `~5–10 credits` (plan-dependent) | Alternate camera physics when Omni stalls |

- Always set `max_credits` (`0` quotes without spending; default safety cap `25`). Always set `on_screen_text: false`.
- **Real example budget:** Generating all 9 real 2026 Team India animated clips (`07_Real_2026_International_And_National_Animated/`) cost **`120 credits` total** across both accounts with zero duplicate renders.

---

## 5. Proven Disability-Preserving Prompt Templates

Replace bracketed slots; **always include explicit preservation phrasing** so Flow never erases wheelchairs, ramps, glasses, or facial identity:

1. **Star Athlete Action (BC3 Ramp / BC2 / BC4):**
   > *"Subtle cinematic 85mm telephoto push-in on the exact same Indian Paralympic Boccia athlete shown in the first frame. Strictly preserve their exact real face, glasses, skin tone, facial expression, body posture, wheelchair, brushed-aluminum BC3 ramp, sports assistant, and jersey text/numbers with zero alteration. Natural breathing and subtle focused eye movement as the leather [red/blue] Boccia ball rolls smoothly off the chute onto the indoor court floor. Realistic broadcast arena lighting, shallow depth of field, authentic documentary 35mm cinema motion. No camera cuts, no zooms, no text overlays, no watermarks."*
2. **Macro Ball-Hits-Jack Impact:**
   > *"Extreme low-angle macro floor-level slow-motion tracking shot on a matte dark indoor Boccia court. A stitched pebble-grain crimson leather Boccia ball glides steadily across the white taped line and cleanly strikes a white leather Jack ball dead-center, pushing the white Jack cleanly forward 20 cm. Crisp physical inertia, subtle realistic overhead stadium specular highlight, natural leather seam detail. Zero hands, zero people, zero text, zero camera cuts."*
3. **Podium / Medal Ceremony (From Real Photo):**
   > *"Gentle cinematic dolly push-in on the exact same Indian athletes standing/seated on the championship podium in the first frame. Preserve every real face, wheelchair, medal ribbon, Indian tricolor flag, and jersey authentically with zero beautification or text hallucination. Subtle proud smiles, soft ambient flag ripple, gentle natural camera breathing. Keep background signage softly blurred in natural bokeh; do not invent or modify any text."*
4. **Arena & Venue Drone (AMTZ / Night Stadium):**
   > *"Smooth sweeping twilight aerial drone crane gliding gently across the exact architectural building facade and indoor stadium courts shown in the first frame. Crisp geometric lines, soft twilight reflections across royal-blue steel glass, subtle warm stadium floodlight halo, silky gimbal stability. Zero people distortions, zero added logos, zero on-screen captions."*
5. **Golden-Sunset Indian National Flag Finale:**
   > *"Slow majestic upward tilt and gentle slow-motion breeze rippling a crisp 24-spoke Indian National Flag (saffron, white with navy-blue 24-spoke Ashoka Chakra, emerald green) against a warm golden-hour sunset sky. Authentic woven cotton texture catching warm rim sunlight, silky 24fps film motion, clean unobstructed negative space in the lower third for typography. Zero text, zero watermarks."*

---

## 6. Troubleshooting & Known Gotchas

| Symptom | Root Cause | Verified Fix |
|---|---|---|
| **90s Upload Timeout on `first_frame`** (`WA0025` with 60+ faces) | Progressive JPEG encoding, huge resolution (`> 3000px`), or extreme face density | Re-encode to **baseline RGB JPEG (`<= 1600px`, Q90)** via Pillow: `Image.open(src).convert("RGB").save(dst, "JPEG", quality=90, progressive=False, optimize=False)`. Confirm 0 credits charged on timeout before retrying! |
| **Celebrity-Face False Positive / Policy Block** | Tight cropped face resembling public figure or ambiguous wording | Widen crop slightly to include jersey/wheelchair/court context, emphasize "authentic documentary Para-sport athlete in competition", avoid celebrity/brand keywords. |
| **Bottom-Right Flow Sparkle Watermark** | Native Flow export overlay | Pass `remove_watermark: true` to `flow_assemble`, or apply localized FFmpeg `delogo` strictly over the sparkle box without cropping athlete frames! |
| **Internal Scene Cut Inside a 4s Clip** | Flow randomly inserts a shot change at `~1.7–2.0s` (e.g., `Jatin_Kushwah_BC4_Seated_And_CloseUp.mp4`, `Vyom_Pawa_BC2_Blue_Ball_Release.mp4`) | Inspect densely (`0.2s` steps) and trim cleanly **before `1.6s`** or **after `2.0s`** — never straddle the jump! |
| **Garbled Wall Banners / Text** | AI hallucinates letters on arena signage behind podium | Reject immediately (e.g., `Sandhya_Bhumij_Gold_Podium_PushIn.mp4`) or mask out with heavy bokeh/real footage swap. |
| **Kodak Sprocket / Black Edge Border** | Film-stock prompt draws frame edges | Apply safe edge crop (`crop L>=10%` on `Through_Wheel_Spokes`, `crop L/R >= 8%` on `Sunlit_Kodak_Boccia_Court_Glide`). |

---

## 7. Real QC Rejection Log (Learn From Mistakes)

- **REJECTED — `Sandhya_Bhumij_Gold_Podium_PushIn.mp4`:** Garbled AI text burned into background banner behind podium. Use real photo `gal_097_gallery_1789877760_3464.webp` or `R2V3_Gold_Silver_Bronze_Boccia_Medals.mp4` instead.
- **REJECTED — Source WhatsApp Photos (`New Folder With Items 2`):**
  - `WA0012` (redundant crop), `WA0013` (Buddha statue tourist shot)
  - `WA0014` & `WA0020` (**Motorola watermark bars** — also rejected pre-queued Flow `scene-04` for Motorola watermark + garbled text!)
  - `WA0029` (torn-paper collage — poor Flow motion source)
  - `WA0018`, `WA0019`, `WA0023`, `WA0030`–`WA0033` (indoor classroom/seminar shots — low visual excitement)
  - `WA0025` (60+ dense faces triggered 90s Flow upload timeout; 0 credits spent)
- **CAUTION — Trim Before `1.85s`:** `Pilsen2026_TeamIndia_Placard_BlueCourt_16x9.mp4` (keep `0.00–1.80s` showing crisp `INDIA` placard) & `DarkArena_Aluminum_Ramp_Hits_White_Jack_TrimBefore185s.mp4`.
- **CAUTION — Trim Start:** `Pilsen2026_GoldPodium_IndianFlag_16x9.mp4` (best window `1.65–3.95s`!).
