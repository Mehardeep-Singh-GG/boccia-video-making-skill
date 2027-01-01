# 05 — Audio Library, Clean-VO Mashups & Tactile SFX DSP Cookbook

Every audio decision, verified BPM, clean-download command, mashup bridge recipe, and physical SFX synthesis formula used across our 35+ broadcast-audited reels.

---

## 1. Verified Punjabi, Hindi & English Track Library

> **Music Policy:** Keep original reference audio intact when faithfully recreating a reference reel (*"jaise like references, vaise vaali, unmen don't change the songs"*). Do **not** bundle commercial songs in Git — fetch clean audio locally or sync from Google Drive `05_REFERENCES_AND_AUDIO/`.

| Track | Artist | Verified BPM / Spec | Best Drop / Window Used | Reel(s) |
|---|---|---|---|---|
| *Wavy* (`02_wavy.wav`) | Karan Aujla | **`90.000 BPM`** | `8.868s -> 24.868s` (exact 6 bars = `16.000s` @ `30fps`) | `09_ReelA`, `17B` |
| *Winning Speech* (`01_winning_speech.wav`) | Karan Aujla | — | Start `18.910s`, drop at `+4.230s` (`song 23.140s`), clean valley ends `37.410s` (`18.50s`) | `10_ReelB` |
| *Born To Shine* (`03_born_to_shine.wav`) | Diljit Dosanjh | **`90.000 BPM`** | `197.500s -> 214.833s` (`17.333s`), drop at `f82` | `11_ReelC`, `V3` |
| *Still Rollin* (`04_still_rollin.wav`) | Shubh | **`93.998 BPM`** | `97.34s -> 115.64s` (`18.30s`), drop snap-open @ `3.88s` | `12_ReelD`, `17C`, `V1` |
| *Tauba Tauba* (`05_tauba_tauba.wav`) | Karan Aujla | — | `16.80s` groove, leather strike @ `12.33s` | `13_ReelE` |
| *Elevated* (`07_elevated.wav`) | Shubh | — | Start `18.760s`, drop @ `22.030s` (`reel 3.270s / f98`), LP ring-out `22.20->24.50s` | `18_Hunted3D` |
| *King Shit* (`06_king_shit.wav`) | Shubh | — | Archive option in `NewYear2027_Punjabi/` | Available |
| *Run It Up* | Hanumankind | — | Custom `31.0s` Chenda intro + hook + stadium chant + `3-2-1` drop | `V1_RunItUp` |
| *Zinda* | Shankar-Ehsaan-Loy / Siddharth Mahadevan | — | `29.5s` solo guitar -> vocal-stomp slams -> *"Kancha Toote!"* smash | `V2_Zinda` |
| *Loser* | Tame Impala | — | Instrumental & official cut (`42–75s` archive) | `01_ExactRef1_V4` |
| *WE ON GO* | BIA | `25 fps` ref | Exact `R2_DbVOO9PD7WD_audio.wav` (`14.040s`) | `07_R2_V3`, `08_R2_DC` |
| *Whatcha Gonna Do* | The Valdons | `25 fps` ref | Exact `R3_DdgUc9ao2Fu_audio.wav` (`10.040s`), apex peak @ `f139` | `02_Reel3_V3` |
| *End of Beginning* (`02_djo_end_of_beginning.wav`) | Djo | `~80 BPM` (`0.75s` beat) | Intro `s=0.100->3.850s`, pre-chorus `33.107->36.107s`, **Chorus 1 drop `s=36.107s`** | **`17E` Mashup** |
| *The Less I Know The Better* | Tame Impala | — | `t_reel = t_song + 6.730s`, bass pluck `s=0.83s`, **massive drop `s=10.06s`** | `17_Ref4` |
| *Uptown Funk* | Mark Ronson ft. Bruno Mars | — | `t_song = t_reel + 58.260s`, start `r=7.380s`, brass drop `8.40s` | `17D_FunkVocal` |
| *Clean Acapella VO* (`01_clean_vo_c3vaS82XZSo.wav`) | `youtu.be/c3vaS82XZSo` | `48 kHz` | Pure `-60 dB` silence gaps: `0.30..3.48s`, `3.92..4.92s`, `5.54..6.06s` | `17B–17E` |
| *The Winner Takes It All* | ABBA | `113.79 BPM` drop | Exact Ref 2 (`DhEu_cMNBTo`) audio (`27.3–29.5s`) | `15_Ref2`, `V6` |

### Clean `yt-dlp` Download Recipe (Node JS Runtime Required for YouTube!)
```bash
# Always pass --js-runtimes node for reliable YouTube extraction, then convert to 48kHz stereo WAV
yt-dlp --js-runtimes node -f "bestaudio" --extract-audio --audio-format wav \
  --postprocessor-args "ffmpeg:-ar 48000 -ac 2" \
  -o "%(id)s.%(ext)s" "https://youtu.be/c3vaS82XZSo"
```

---

## 2. Bleed-Free Clean-VO + Song Intro Mashup Architecture (`17E` Blueprint)

Problem solved: Ref 4's original Instagram audio had distracting old guitar bleeding under the spoken outro *"And with that, the 2026 season comes to an end. Good night."*

**Solution (`Ref4_17E_EndOfBeginning/build_audio_17E.py`):**
1. **VO Processing (`01_clean_vo_c3vaS82XZSo.wav`, `VO_SHIFT=+0.050s`, cut at `6.045s`):**
   - `2nd-order Butterworth` HPF @ `85 Hz`.
   - `50 ms` sine fade-in / `45 ms` cosine fade-out.
   - Broadcast commentator compressor (`thr=-22 dB`, ratio `~2.4:1` via `(env/thr)^(-0.58)`).
   - Presence peak EQ: `iirpeak(3200 Hz, Q=1.4)` blended `+0.34`.
   - Normalize active RMS (above `-40 dBFS`) strictly to **`-13.8 dBFS`**!
2. **Real `0:00` Song Intro (`t_reel = 0.350 -> 4.100s`):**
   - Preceded by a delicate `295 ms` reversed chord air-breath (`350–2600 Hz`, `-11 dB`).
   - Exact **9 × `0.750s` beats** before Chorus 1 drop (`7.100s`)!
   - Carve subtle vocal pocket (`-25%` of `950–3200 Hz` bandpass) + duck `-5.2 dB` under VO, blooming warmly to `-2.5 dB` inside the natural speech pause (`3.35–3.92s`).
3. **On-Beat Harmonic Bridge (`t_reel = 4.100 -> 7.100s`):**
   - Exact `65 ms` equal-power crossfade from **D major intro** into **B minor relative-minor pre-chorus build** (`s=33.107 -> 36.107s`).
   - Duck crisp `-9.2 dB` under *"Good night."* (`5.64–6.02s`), snap straight back to `0.0 dB` for the real `35.357s` snare stop + `0.60s` breath + **`7.100s` Chorus 1 Drop!**
4. **Non-Looping Resolve (`26.05 -> 27.50s`):** Smooth `cos^1.85` fade-out (or gentle LP sweep down to `1100 Hz` like `Ref 5 / Shubh - Elevated`!).

---

## 3. Reference-Grade Physical SFX DSP Cookbook

**Hard Rule:** **ZERO** cheesy synth chimes, sci-fi laser zaps, arcade beeps, or muddy cavern booms. Every sound effect comes from our real NumPy/SciPy module [`scripts/sfx_dsp_toolkit.py`](../scripts/sfx_dsp_toolkit.py)!

| SFX Name | Physical Inspiration | Exact DSP Recipe | Typical Level (rel. music) |
|---|---|---|---|
| **Typewriter / UI Pop** | Mechanical keycap / card snap | BP noise `750–4800 Hz`, `τ=2.8 ms` + sine body `pitch*(1+0.65·e^(-t/2.2ms))`, `τ=5.2 ms`, `dur=28 ms` | `-7 to -13 dB` |
| **Odometer Ratchet + Lock** | Split-flap airport departure board | Ascending ticks `960 → 1740 Hz` (`dur=19 ms`) ending on heavy latch slam (`195 Hz` thud + `1750 Hz` click) | `-10 dB` ticks, `-5.5 dB` lock |
| **Stereo Triptych Slam** | Heavy editorial shutter boards | Pitch-swept punch `132 / 148 / 165 Hz` (`τ=26 ms`) + BP latch `850–5200 Hz` panned `L=-0.60, C=0, R=+0.60` | `-4.8 to -8.5 dB` |
| **DSLR Leaf-Shutter** | Leica/SLR double-curtain click | Blade 1 BP `1300–7400 Hz` (`τ=2.5 ms`) + Blade 2 @ `+11 ms` (`×0.65`) + tiny ring `1780 Hz` (`+1 semitone`/cut!) | `-5.0 to -11.5 dB` |
| **Flash Capacitor Whine** | Disposable camera RC charge! | **Exponential sine sweep `1760 → 5250 Hz`** (`u^0.88`) + `0.14×` 2nd harmonic + paired BP pink-air swell (`900–5600 Hz`), `dur=2.84s`, hard `8 ms` cutoff right before flash! | `-7.2 dB` |
| **Xenon Flash `chk-POP!`** | Physical strobe discharge burst | High snap `2300–10500 Hz` (`τ=4 ms`) + mid air `350–3200 Hz` (`τ=38 ms`) + soft `185 Hz` pop | `-3.8 to -6.5 dB` |
| **Tape / Air Zip-Whip** | High-velocity reel whip-pan | `1/f` pink noise sweep `160–900 -> 1400–6800 Hz` + rising `280 → 3800 Hz` tape harmonic + sharp transient snap at peak `u=0.72` | `-3.8 to -6.5 dB` |
| **Leather Boccia Smash** | Stitched pebble-grain ball impact | Core `58 + 90·e^(-t/25ms) Hz` (`τ=95 ms`) + leather slap `620–3200 Hz` (`τ=6.5 ms`) + floor knock `180–520 Hz` + 3–4 stereo scatter roll taps (`42–195 ms`) | `-10.0 to -11.2 dB` |
| **Dry Sub-Drop / Boom** | Tight cinema chest-thump | Pitch drop `110 → 31 Hz` (`τ=115 ms`), `exp(-t/0.30)`, `+0.24×` 2nd harmonic (phone-speaker audibility!) + `65–340 Hz` punch, `tanh` warm soft-clip | `-4.2 to -11.6 dB` |
| **Firework Whistle + Burst** | Aerial mortar pyrotechnics | Whistle: tube thump `105→60 Hz` + sweep `1350→3200 Hz` + hiss; Burst: `32+72·e^(-t/55ms)` boom + concussion `70–460 Hz` + `34–42` stereo ember crackles (`2200–10200 Hz`) | `-3.6 to -9.0 dB` |
| **Subtle Medal Clink / Gold Shimmer** | Olympic metallic glint (sparse!) | Clink: `4120 / 6390 / 8840 Hz` tiny `32 ms` decay; Shimmer: `D7 / A7 / D8` + `5.4–11 kHz` whisper air halo | `-13.5 to -14.5 dB` |

> **Subtle vs. Vivid SFX Level Guide:**
> - **Subtle Broadcast Reels (`R2 DC`, `Reel A–E`, `Reel 18`):** Cap SFX stem at **`-9.5 to -10.5 dB`** rel. music peak so music drives effortlessly.
> - **Ref 4 Stylized Kinetic Reels (`17D`, `17E`):** Push signature physical cues forward to **`-4.0 to -8.0 dB`** so odometer locks, capacitor whines, camera flashes, and fireworks hit with iconic punch!

---

## 4. Mandatory 2-Pass EBU R128 Broadcast Mastering Command

Never ship unmastered or 1-pass `loudnorm` audio! Always measure Pass 1 JSON, then run Pass 2 linear mode + safety limiter (or call `master_loudnorm()` in `scripts/sfx_dsp_toolkit.py`):

```bash
# Pass 1: Measure loudness stats
ffmpeg -hide_banner -nostats -i mix_raw.wav \
  -af "loudnorm=I=-14.0:TP=-1.9:LRA=11:print_format=json" \
  -f null -

# Pass 2: Linear loudnorm + true-peak guard (leaves room for AAC +0.3–0.6 dB overshoot!)
ffmpeg -y -v error -i mix_raw.wav \
  -af "loudnorm=I=-14.0:TP=-1.9:LRA=11:linear=true:measured_I=<I>:measured_TP=<TP>:measured_LRA=<LRA>:measured_thresh=<TH>:offset=<OFF>,alimiter=limit=-1.7dB:attack=2:release=40:level=disabled,aresample=48000" \
  -ar 48000 -ac 2 -c:a pcm_s24le audio_master_14lufs.wav

# Final mux into H.264 video master (zero re-encode on video!)
ffmpeg -y -v error -i video_only.mp4 -i audio_master_14lufs.wav \
  -map 0:v:0 -map 1:a:0 -c:v copy \
  -c:a aac -b:a 192k -ar 48000 -ac 2 \
  -movflags +faststart -shortest final_master.mp4
```

**Verify with:** `python3 scripts/audit_broadcast_spec.py final_master.mp4` -> must report **`I = -14.0 ± 0.3 LUFS`** and **`TP <= -1.5 dBFS`**!
