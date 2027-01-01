---
name: flow-mcp
description: Drive Google Flow (flow.google.com) via flow-mcp MCP server or its local Studio HTTP API to create reusable characters, free Nano Banana 3 keyframes, and Veo / Omni video clips using Google Flow credits.
---

# Flow MCP (`flow-mcp`)

Drive **Google Flow** (`https://flow.google.com/`) through a dedicated Chrome session (`~/.flow-mcp/chrome-profile`), spending the user's Google Flow credits rather than the pay-per-use video API.

## Install & Paths

- **Repository / build:** Place at `~/flow-mcp` (never place in `~/Downloads`, `~/Documents`, or `~/Desktop` on macOS due to TCC/EPERM restrictions).
- **Entrypoints:**
  - MCP stdio server: `~/flow-mcp/dist/index.js`
  - One-time Google sign-in helper: `cd ~/flow-mcp && npm run login`
  - Standalone Studio panel + local HTTP API: `cd ~/flow-mcp && node dist/studio.js`
- **Dedicated Chrome profile:** `~/.flow-mcp/chrome-profile` (CDP port `9333`).
- **Generated media output:** `~/flow-mcp-out/<project>/` (overridable via `FLOW_MCP_OUTPUT`).
- **Local API token:** `~/.flow-mcp/token` (generated per run by the server owner).

## First-Time Login

1. Run:
   ```bash
   cd ~/flow-mcp && npm run login
   ```
2. Sign into Google **by hand** in the dedicated Chrome window, open or create a Flow project, and **leave the Chrome window open**. Never type credentials or bypass authentication.

## Local Studio HTTP API

When calling from shell or scripts (or before MCP reload), talk to the running server on `http://127.0.0.1:8787`:

```bash
TOKEN=$(cat ~/.flow-mcp/token)
curl -s -X POST http://127.0.0.1:8787/api/status \
  -H "content-type: application/json" \
  -H "x-flow-token: $TOKEN" \
  -d '{"detailed":true}'
```

Key endpoints match the MCP tools (`status`, `generate`, `wait`, `cancel`, `retry`, `assets`, `download`, `character`, `characters`, `character_edit`, `new_project`, `extend`, `continue_shot`, `assemble`, `transcribe`, `captions`, `narrate`, `voices`, `techniques`, `presenter`, `trash`).

## Dual-Account Parallel Mode (Optional Second Account)

Run a second isolated Google Flow instance simultaneously (no conflict with Account 1 on `9333` / `8787`):

- **Env vars:** `FLOW_MCP_HOME=$HOME/.flow-mcp-2`, `FLOW_MCP_CDP_PORT=9334`, `FLOW_MCP_PORT=8788`
- **Persisted Chrome profile:** `$HOME/.flow-mcp-2/chrome-profile` (isolated standard Chrome window, not `--headless`, since Flow auth/UI require a standard Chrome context)
- **Token path:** `$HOME/.flow-mcp-2/token`
- **HTTP API call pattern:**
  ```bash
  TOKEN=$(cat ~/.flow-mcp-2/token)
  curl -s -X POST http://127.0.0.1:8788/api/status \
    -H "content-type: application/json" \
    -H "x-flow-token: $TOKEN" \
    -d '{"detailed":false}'
  ```
- Always call `/api/wait`, `/api/retry`, and `/api/download` on the same port (`8787` or `8788`) that queued the job.

## Core Production Workflow

1. **Always call `status` first.** Confirm the user is signed in, a Flow project is open, and note the current plan and remaining credits. If `status` returns a `hint`, relay it to the user and stop.
2. **Create reusable characters first (free).** Call `character` (`flow_character`) with `describe` (or `image`). Reference them in image scenes as `"asset:<Name>"`.
3. **Generate keyframes before spending video credits (Prefer Internal NB3 when Flow is busy!).**
   - **Parallel / multi-process rule:** Whenever multiple Flow processes/queues are running concurrently, generate keyframes internally via the built-in **`image-generator` subagent (Nano Banana / NB3)** using real reference photo paths and target aspect ratio (`9:16` / `16:9`). Save approved PNG/JPG paths and pass them straight into Flow as `first_frame` / `last_frame`, reserving Flow's browser queue strictly for **video clip generation**.
   - Inspect every keyframe visually with `read_file` before animating.
4. **Tell the user the expected credit total before spending credits.**
   - `Nano Banana 3` images: **0 credits**
   - `Omni 1.2 Flash` (720p): **3 credits/s** up to 10s (4s = 12, 8s = 24, 10s = 30), then 6 credits/s (15s = 60); 360p is one-third of that.
   - `Veo 3.1 - Lite`: 4, 6, or 8s (8s ≈ 5–10 credits depending on plan).
5. **Never combine `first_frame` and `reference_images` on a Flow video scene.** Flow's composer accepts **either** `first_frame`/`last_frame` **or** `reference_images`, never both. For controlled motion from an approved keyframe, pass `first_frame` only and repeat the full character/location description in the prompt.
6. **Set `max_credits` on every generation call** (default safety cap is `25`; `0` quotes without spending). Set `on_screen_text: false` on video scenes so Flow doesn't burn garbled captions into the footage; composite crisp typography locally.
7. **Queue all scenes of a stage in one `generate` call** so numbering and chaining work cleanly, then poll `wait` (`timeout_seconds: 40`) repeatedly until `finished: true`. Any call returning `still_working: true` with a `task_id` must be polled via `wait` using that `task_id`—never re-issue the original call.
8. **Download, inspect, and assemble locally.** Check start/mid/end frames of every generated clip, trim cleanly, remove any bottom-right Flow sparkle watermark with `assemble` (`remove_watermark: true`) or localized FFmpeg `delogo` (without cropping), grade, mix music/SFX to `-14.0 LUFS`, and run `ffprobe` QA before finishing.
9. **Boccia India Upload Timeout Tip:** Progressive JPEGs occasionally stall Flow's upload processor at 90s; convert input photos to **baseline RGB JPEG** before passing as `first_frame`. Always preserve athlete disabilities, wheelchairs, ramps, and exact faces 100%.
