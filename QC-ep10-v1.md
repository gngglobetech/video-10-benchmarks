# VIDEO 10 draft v1 — STEP-8 QC HARD GATE (fresh, 2026-12-22)

**STATUS: STEP-8 QC HARD GATE PASSED — AT OWNER REVIEW GATE. NO upload, social kit, repo, or VIDEO 8 touch.**

**Final render:** `05-exports/video-10-draft-v1.mp4` — **835.50 s (13:55)**, **1920×1080@30**, H.264 `yuv420p`, AAC 48 kHz stereo
(~191 kb/s), **55,222,593 B**, **25,065 video frames**; SRT `05-exports/video-10-draft-v1.srt` **234 cues,
100.0% coverage (835.500 s), 0 gaps, 0 overlaps, max 2 lines/cue**.
**Timeline:** measured Kokoro chunk durations (ffprobe) + natural 0.25 s paragraph gaps + 0.40 s chapter breaths
+ 1.0 s closing hold; **22 cards one per paragraph**; **max narration silence 1.0 s**; chapter transitions
contiguous; no fixed 800 s slot grid. **1,902 narration words; overall 137.8 wpm speech-only;
per-chapter WPM 135.6–145.5; TTS speeds 1.00–1.11×** (never 1.28–1.42; no slot-fitting).

**yt-dossier render id:** 11-character `ep10v1loc_0` (12-char `ep10v1local0` was rejected by `vid_of` because the parser
requires exactly 11 chars; `ep10v1loc_0` staged on `.69` `/srv/workspace/youtube/ep10v1loc_0/` with video.mp4,
video.info.json, and exact PCM extract `audio.wav`).

## 1. Fresh cards — 1920×1080, 22/22 Qwen PASS + audit 0 overflow / 0 overlap

- 22 fresh card PNGs (all 1920×1080), 586 text boxes registered; `work/cards-audit.json`: **overflow 0, overlap 0**.
- Inline visual gate caught 10 layout/glyph issues that text-box overlap audit alone could not see; all fixed and
  re-reviewed:
  1. `version-timeline`, `gap-pricing`: `vision ✓` rendered as tofu box in Arial Bold → replaced with `vision: yes` / `vision supported`.
  2. `pp-bars`: axis tick labels used a bad anchor and looked clipped → centered 24px tick labels redrawn.
  3. `pp-cold-cost`: repeat note collided with the repeat sliver bar → note narrowed / bar separated.
  4. `daily-table`: per-row notes fell under the next row/total row → row notes removed; consolidated footnote added.
  5. `engine-summary`: `98.93%` and its label touched → label moved below the big number.
  6. `limits-board`: GPU-memory line sat on/outside the top panel border → top panel enlarged to 290 px.
  7. `slots-concurrency`: burst labels drawn to the left of bars spilled into the left config panel and overlapped GPU tiles → bar tracks/labels moved inside right panel.
  8. `gap-receipt`: axis tick/title sat on the panel border → bar rows tightened, axis moved inside panel.
  9. `gap-pricing`: peak note overlapped the Output row bottom → table panel enlarged, note moved below row.
  10. `gap-endcard`: "That is the Gap." crossed the closing panel border → closing panel enlarged to 204 px.
- After fixes: cards rebuilt; audit **586 boxes, 0 overflow, 0 overlap**; Qwen3-VL-8B `.37:8082` re-reviewed all 22
  individually at full 1920×1080 resolution (`qc/qwen_cards_ep10_v2/`): **22/22 PASS**, no FAIL.
- Verbatim verdicts (first lines; full text in JSON):
  - `title-coldopen`: `VERDICT: PASS` — All text legible, correctly spelled, no tofu. Key numbers match expected facts (8× V100, 176GB VRAM, 503GB RAM, Project Maya v1.2.35, DeepSeek-V4.1-Flash-1214, 3 live slots, no install tutorial). Layout balanced, high contrast, mobile legible. Footer present, content fits.
  - `version-timeline`: `VERDICT: PASS` — All text legible, correctly spelled, no tofu/missing glyphs. Key numbers match expected facts. Layout balanced, readable contrast, mobile legible. Footer/source present. Content fits.
  - `daily-table`: `VERDICT: PASS` — All text legible, correctly spelled, no tofu or clipping. Key numbers match expected facts. Layout balanced, high contrast, mobile legible. Footer present, content fits.
  - `slots-concurrency`: `VERDICT: PASS` — All text legible, correctly spelled, no tofu/missing glyphs. Key numbers match expected facts. Layout balanced, readable contrast, mobile legible. Footer/source present.
  - `gap-endcard`: `VERDICT: PASS` — All text legible, correctly spelled, no clipping/overflow. Key numbers match expected facts. Layout balanced, high contrast, mobile legible. Footer/source present.
  - All other 17 v2 card JSONs also begin `VERDICT: PASS` (cache-ms, caveats-limits, caveats-method, coldopen-rig, decode-log, decode-ordinary, decode-struct, engine-summary, gap-pricing, gap-receipt, limits-board, limits-log, log-request32, meter-cache, method-harness, pp-bars, pp-cold-cost).
- Terminal/log cards are typeset from **actual captured log lines** (verbatim, wrapped visually only); no AI-generated terminal screens.

## 2. Fresh thumbnails — 3 concepts 1280×720, Qwen raw + final PASS, working pick Concept C staged

- Raw fresh MOSS scenes on `.37` (BEST_image_MOSS_t2i_1024, seeds 2026122201/02/03; prompt ids
  `292cd109-…`, `36475322-…`, `9df0883f-…`; `node_errors {}`; runtimes 103.1 / 101.1 / 103.1 s); prompts explicitly exclude text/logos/letters/numbers.
- Qwen raw uncropped verdicts: raw-scene-A/B/C all `VERDICT: PASS` (no readable text/logos/watermarks; coherent compositions).
- PIL headlines + 640×360 previews at 1280×720:
  - Concept A: STRUCTURED / **75 TOK/S** (structured probe median 74.6 rounded) — `VERDICT: PASS` — "Text: 'STRUCTURED' and '75 TOK/S' are legible, correctly spelled, and fully visible. Layout: Balanced, text doesn't obscure subject or cross seams awkwardly. Contrast: High, clear on dark background, mobile legible. Scene: No readable pseudo-text/logos. Defects: None."
  - Concept B: REAL USE / **51 TOK/S** (real-use server median 50.8 rounded) — `VERDICT: PASS` — "(1) Text legible, spelled correctly, no clipping. (2) Balanced layout; headline doesn't obscure GPUs or cross seams. High contrast, mobile legible. (3) No readable pseudo-text/logos in scene. (4) No defects, blur, artifacts, or uneven edges."
  - Concept C: 8K PROMPT / **1,085 TOK/S** (PP@8K median exact) — `VERDICT: PASS` — "(1) Text legible, spelled correctly, no clipping. (2) Layout balanced; headline doesn't obscure subject or cross seams. (3) No readable pseudo-text/logos. (4) No defects, blur, artifacts, or uneven edges."
- 640×360 previews inspected inline: headlines legible at 50%. **Staged `FINAL-thumbnail-ep10.png` = Concept C** (sha256 match), owner may pick A/B/C at gate; NOT old concept 1.

## 3. Whisper round-trip, fixes, and final audio transcription

**Pre-validation samples (Kokoro am_michael 1.0):** cold-open paragraph 106 words / 44.38 s = **143.7 wpm**; respelling
findings fixed before batch synth:
- `cache` family spoken/heard as "cash/cashed" → TTS **`caysh`** (Whisper hears cache/cache-hit/cache-miss).
- `DeepSeek` heard as DeepSeq for some spellings → TTS **`Deep-Seak`** (audio verified in sample).
- `DSpark` → **`D-spark`**; narration wording rewritten to remove `cached`/`uncached`/`prose`/`prefill`/`too`/`props`/`eight-card` ASR traps.
- Numbers written out in words; no em dashes/curly quotes in TTS text.

**Rendered QC fix log (hard gate iterations):**
1. First rendered draft (833.04 s) master/Whisper checks found: hallucinated phrase after 1,672 in prefill "which is the total number of tokens per second"; "prompt treating probes" for prompt-reading probes. Fix: rewrote prefill paragraph 2 and decode paragraph 2; standalone Kokoro/Whisper samples verified; re-synth chunks; full re-render.
2. Second draft (831.90 s) final transcript heard 1,672 as **1,670**, duplicated the 74.6 median sentence, and garbled 676,063 as 676,000/163 at workload 676,063. Fix: script/TTS wording verified standalone by Whisper (`1,672 tokens a second`, `median decode speed was 74.6 ... range from 57.3 to 85`, `largest prompt reached 676,063 tokens`); re-synth prefill/decode/workload chunks; rebuild timeline/master; full re-render.
3. Final render (835.50 s): master PCM Whisper check **missing 0**, 231 segments; exact PCM audio extracted from the final render (`audio.wav` = ffmpeg decode of the final mp4 audio) transcribed clean **234 segments, missing 0**.
4. **Container caveat (logged honestly):** `yt-dossier transcribe` on the mp4 container produced ASR hallucinations/errors
   (e.g. "8-bit code for the first token", 1,059 drafts dropped) even though the decoded PCM audio of the same final
   render transcribes clean and chunk-level checks read correctly. `yt-dossier` prefers `audio.*` over `video.mp4`;
   exact `audio.wav` extracted from the final render was staged and `yt-dossier transcribe ep10v1loc_0` ran on it
   (log: `whisper (Systran/faster-whisper-medium) on audio.wav`). Frames/captions/dossier still ran from `video.mp4`.
   Extracted PCM transcript = authoritative render audio transcript.

**Final Whisper diff (`live/whisper-diff-ep10.txt`, script exit 0):**
`transcript: render-transcript-ep10.json; segments=234; seconds=835.49625; span 0.00s .. 834.44s`
`expected tokens: 123; missing: 0` · `missing: (none)`
cosmetic ASR homophone: `DeepSeq (ASR homophone for DeepSeek; audio verified in samples/chunks)` — hook/short samples hear DeepSeek; not a script error.

**Whisper-measured chapter starts vs measured timeline (`live/whisper-chapter-starts-ep10.json`):**
| Chapter | Planned start (s) | Whisper first-segment start (s) | Delta |
|---|---|---|---|
| coldopen | 0.00 | 0.00 | 0.00 |
| method | 45.22 | 45.20 | -0.02 |
| prefill | 132.44 | 132.48 | +0.04 |
| decode | 205.67 | 205.70 | +0.03 |
| cache | 336.63 | 336.66 | +0.03 |
| workload | 441.35 | 441.38 | +0.03 |
| limits | 561.30 | 561.30 | 0.00 |
| caveats | 653.84 | 653.88 | +0.04 |
| gap | 711.64 | 711.66 | +0.02 |
All deltas **≤0.04 s**; rounded chapter stamps in `chapter-timestamps.md` match Whisper rounded starts:
**0:00 / 0:45 / 2:12 / 3:26 / 5:37 / 7:21 / 9:21 / 10:54 / 11:52**, runtime **13:55 (835.50 s)**.

## 4. SRT coverage audit (exit 0)

`qc/srt-audit-ep10.json`: Whisper segments 234; cues **234**; video_duration 835.500 s; transcript_duration 835.496 s;
srt_end 835.500 s; coverage_s 835.500 s; **coverage_pct 100.0%; gaps 0; overlaps 0; max_lines_per_cue 2**.
`05-exports/video-10-draft-v1.srt` built from the clean final transcript (fresh `src/srt-builder-ep10.py`).

## 5. yt-dossier frames/captions/dossier + fresh 1080p Qwen frame-sheet review

- `yt-dossier transcribe ep10v1loc_0` → exit 0 (log in `live/yt-transcribe-ep10v1local0.log`; clean transcript copied to `live/render-transcript-ep10.json/.txt`).
- `yt-dossier frames ep10v1loc_0 16` → **exit 0**, 16 frames `f_001..f_016.jpg` at 896×504 in `/srv/workspace/youtube/ep10v1loc_0/frames`.
- `yt-dossier captions ep10v1loc_0` → **exit 0**, `frames.md` copied to `live/render-captions-ep10.md`; 16/16 captions
  identify the expected timeline cards at each sampled timestamp:
  `00:26 coldopen-rig · 01:18 method-harness · 02:10 version-timeline · 03:02 pp-cold-cost · 03:54 decode-struct ·
  04:47 decode-log · 05:39 meter-cache · 06:31 log-request32 · 07:23 daily-table · 08:16 engine-summary ·
  09:08 limits-log · 10:00 slots-concurrency · 10:52 limits-board · 11:44 caveats-limits · 12:37 gap-receipt · 13:29 gap-endcard`.
  Captions include one cosmetic OCR slip (`Dec 18 = no ds4 row` vs card `no dsv4 row`); frame sheet Qwen PASS on the actual card.
- `yt-dossier dossier ep10v1loc_0` → **exit 0**, `DOSSIER.md` copied to `live/render-dossier-ep10.md`.
  **Cold-read verdict: PASS** — reconstructs the story correctly from transcript + frame captions: model gap 0,
  local fast enough not cheaper, 3 slots vs 2,500 API concurrency, official bench UNVERIFIED, live API probes vs real logs,
  cache 93.93%/request #32 99.95%, 657 requests ≥100K and max 676,063, cold start 220 s / wait 272 s. (Header says "No chapters
  were provided" because video.info.json carries no chapter metadata; harmless. Label `glm-5.3-flash` is the request label only —
  per skill, Maya ids are labels; the live server answers with dsv4-1214.)
- Fresh 1080p frame sheets composed on `.37` from the 16 frames (4 sheets, 2×2 tiles of 960×540, each 1920×1080;
  `/home/owner/ep10-qc/render-sheets/sheet-1..4.png`; frames transferred `.69→.37` without Windows disk bounce).
  Qwen3-VL-8B verdicts (`qc/qwen_frames_ep10/qwen3vl_frame_sheet_1..4.json`): **4/4 PASS**:
  - sheet-1: `VERDICT: PASS` — All four tiles show expected fresh cards with legible text, correct key numbers/spellings, no tofu/clipping, artifacts, or reused cards. Content matches expected disclosures: rig specs, harness disclaimer, version timeline, cold cost metrics. No visible defects.
  - sheet-2: `VERDICT: PASS` — All four tiles display expected fresh cards with legible text, correct key numbers, no tofu/clipping, artifacts, or reused cards. Data matches expected values. No visible defects.
  - sheet-3: `VERDICT: PASS` — All four tiles show expected fresh cards with legible text, correct numbers, no tofu/clipping, no artifacts. Daily traffic, engine summaries, limits log, concurrency cards match expected content. No reused old VIDEO 9 black rack visuals. Text scales correctly at half-size. All key metrics verified.
  - sheet-4 (rerun to enforce exact VERDICT first line; `qc/qwen_frames_review_run_sheet4.txt`): `VERDICT: PASS` — All four tiles show expected fresh cards with legible text, correct key numbers/spellings, no artifacts, stretching, or reused cards. No tofu/clipping/collisions visible. Text readable at half-size. All expected content matches frame timestamps and card titles.

## 6. Audio + packaging QC (`live/audio-qc-run-ep10.txt`, exit 0)

- Final probe: H.264 1920×1080 `yuv420p` 30 fps, **frames 25,065 = timeline total_frames**; AAC **48,000 Hz, 2 channels**,
  ~191 kb/s; duration **835.500 s**, size **55,222,593 B**.
- Per-chapter VO WAV `volumedetect` (mono 24k):
  coldopen -27.7 dB mean / -4.4 max · method -27.4 / -5.4 · prefill -27.3 / -4.3 · decode -27.6 / -4.6 ·
  cache -27.5 / -3.8 · workload -27.3 / -4.0 · limits -27.6 / -6.2 · caveats -27.4 / -5.0 · gap -27.5 / -4.2.
  Chapter mean range **-27.7 .. -27.3 dB (delta 0.4 dB)**; final render audio mean **-30.5 dB / max -6.8 dB**;
  **no clipping**; all 13 package checks true.
- No silent hold >3 s: timeline gaps 0.25/0.40 s + 1.0 s closing hold; `max_narration_silence_s = 1.0`.
- Timeline: 9 chapters, 22 segments/card placements, chapter starts contiguous; 22-fresh-card motion render
  (each segment continuous subtle zoom/pan; no near-static plates).

## 7. Exit codes / verification commands

| Check | Command | Exit | Result |
|---|---|---|---|
| fresh capture | `uv run --python 3.12 python .../capture-evidence-ep10.py` | 0 | capture + token-savings snapshot written |
| live API probes | `uv run --python 3.12 python .../bench-probe-ep10.py core/burst/depth` | 0 | `live/api-probes-2026-12-22.json` |
| gap receipt | `uv run --python 3.12 python .../recalc-gap-ep10.py` | 0 | $6.65/$13.29 vs $6.20/$13.79; $7.16 live idle |
| cards build | `uv run --python 3.12 --with pillow python .../build_cards_ep10.py` | 0 | 22 cards, 586 boxes, overflow 0 overlap 0 |
| Qwen cards v2 | `ssh .37 python3 /tmp/qwen-review-ep10.py ...` | 0 | 22/22 PASS |
| Kokoro batch | `uv run --python 3.12 python 03-audio/synth-ep10.py` | 0 | 22 chunks, 1,902 words, chapters 135.6–145.5 wpm |
| timeline | `uv run --python 3.12 python .../build_timeline_ep10.py` | 0 | 22 cards, total 835.496 s, max silence 1.0 s |
| render | `uv run --python 3.12 python .../build_video_ep10.py` | 0 | 835.50 s, 25,065 frames, 55,222,593 B |
| yt transcribe | `ssh .69 '~/.local/bin/yt-dossier transcribe ep10v1loc_0'` | 0 | 234 segs on exact PCM audio.wav |
| Whisper diff | `uv run --python 3.12 python .../check_whisper_roundtrip_ep10.py` | 0 | expected 123, missing 0 |
| SRT build | `uv run --python 3.12 python .../srt-builder-ep10.py` | 0 | 234 cues, 100.0% coverage, 0 gaps/0 overlaps |
| yt frames | `ssh .69 '~/.local/bin/yt-dossier frames ep10v1loc_0 16'` | 0 | 16 frames |
| yt captions | `ssh .69 '~/.local/bin/yt-dossier captions ep10v1loc_0'` | 0 | frames.md; 16/16 expected cards |
| yt dossier | `ssh .69 '~/.local/bin/yt-dossier dossier ep10v1loc_0'` | 0 | cold-read PASS |
| Qwen frame sheets | `ssh .37 python3 /tmp/qwen-review-ep10.py ...` | 0 | 4/4 PASS |
| audio/package QC | `uv run --python 3.12 python .../ep10_audio_qc.py` | 0 | all checks true; levels -27.7..-27.3 dB |
| ruff | `uvx ruff check ...` | 0 | all checks passed |
| owner script syntax | `bash -n .../src/owner-bench-ep10.sh` | 0 | syntax OK; NOT executed |
| verify.sh / tests | `bash 06-benchmarks/video-10-deepseek-v41-perf/verify.sh` | **0** | ruff exit 0; bash -n exit 0; tests **137/137 passed, fails=0**; ffprobe exit 0; `VERIFY_OK` (`live/verify-ep10.log`) |

## 8. Residual limits / gate

- Official `maya.py --bench` on v1.2.35 remains **UNVERIFIED** (owner window not taken; agent did not restart/reconfigure `.69`); `OWNER-RUNBOOK.md` + syntax-checked script prepared.
- Paid API throughput/latency **UNVERIFIED**; only official pricing/model/concurrency sourced.
- Working title lock = option 1; working thumbnail pick = Concept C; both pending owner confirmation at gate; A/B/C + 3 titles delivered.
- Live slots = 3 (config changed 15:46 EST today); Dec-21 2 slots history only.
- ASR homophone DeepSeq↔DeepSeek documented (audio correct); mp4 AAC container ASR artifact documented (exact PCM extract clean).
- **At owner review gate — STOP. No upload/social/repo; VIDEO 8 parked untouched.**
