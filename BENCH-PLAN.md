# VIDEO 10 — BENCH-PLAN (fresh, written 2026-12-22)

**Episode:** open-source LLM performance on the Tesla V100 home lab — **DeepSeek-V4.1-Flash-1214**
on the 8× Tesla V100 rig (3×32 GB + 5×16 GB = 176 GB VRAM; 503 GiB RAM) running Project Maya.
**Performance episode, not an install tutorial.** Installation/workflow gets at most one short beat
(≤45 s). Everything in this package and episode is built fresh; VIDEO 9's script, VO chunks, cards,
thumbnail scenes/concepts, clips, slot grid, and capture numbers are NOT reused. Old Dec-16 install
and Dec-21 v1.2.35 upgrade reports are factual references only (version timeline + setup context).

**Live preflight (read-only, 2026-12-22 16:34 EST, captured before this plan was finalized):**
- `.69` health: `status ok`, engine `v1.2.35`, model `dsv4-1214`, `model_label DeepSeek V4.1 1214 ·
  Maya-S`, context `1,048,576`, text+image, default temp/top_p 1.0, reasoning high.
- Git: `git describe` v1.2.35; HEAD `48e7fc22`. Tags (annotated tag object → peeled commit):
  v1.2.19 tag `cac5afaa` → `f8cbd3e0` (Dec 15); v1.2.21 tag `d568524d` → `e625ac9a` (Dec 16);
  v1.2.22 tag `838933c4` → `223fb900` (Dec 17); v1.2.35 tag `b3eea77e` → `48e7fc22` (Dec 20).
  Backups present: pre-v1.2.22-20261217-200241 (55 files), pre-v1.2.35-20261221-193127 (52 files).
- Live config `maya-dsv4-1214.json`: `--tp 2 --dspark on --cpu-threads 28 --parallel 3 --ablate ...
  --ablate-default off`; env `DS4_TP_GGUF_UNEVEN=1`. `/props` reports **total_slots 3**, not 2.
  Server log shows restart 15:46 today and `15:50:29 3 conversations at once (--parallel)`.
  **Important:** the kickoff text carried 2 slots from Dec-21 capture; live truth on Dec-22 is
  **3 slots**. Record this change explicitly in D4/script and PROJECT-STATE; never claim 2 slots
  as current. Historical Dec-21/Dec-16 facts can mention 2 slots only as history.
- GPU idle at 16:34: 31,992/32,048/31,990 MiB on the three 32 GB cards;
  15,656/15,340/15,310/15,698/14,444 MiB on the five 16 GB cards; ~41–47 W per card, 0 % util.
  RAM 503 GiB total / 461 GiB available; swap 0 used; 12 TB root 5.0 T used (47 %).

**Safety / boundaries:** SSH/get/log reads only. No restart, no config change, no `/api/savings/reset`,
no second model server, no GPU load on `.69` outside normal API probes. `.69` serves this OpenCode
session itself, so probes are serialized/kept light and run in a quiet shell step; a long 256K probe
is run in background and not mixed with dependent steps. `.37` is the ComfyUI + Qwen reviewer host.
Never paste credentials. Media is not committed.

## D1 — Fresh read-only capture on `.69` (2026-12-22)

**Goal:** a new raw snapshot dated 2026-12-22, not reusing ANY VIDEO 9 capture numbers. Meter grew
since Dec-21; re-pull bands, daily rows, logs, GPU state.

**Capture (fresh scripts in `src/`):**
1. `src/capture-evidence-ep10.py` — remote read-only Python probe over SSH → `live/capture-2026-12-22.json`:
   - health (`:8090/health`), models (`/v1/models`), `/props` (slots, ctx, alias);
   - VERSION, `git describe`, HEAD commit/subject, `git tag` peeled commits + dates for v1.2.19,
     v1.2.21, v1.2.22, v1.2.35, backup dirs `.last-backup-*` metadata;
   - config JSON (`maya-dsv4-1214.json`) + live engine cmdline from `/proc`;
   - process tree, RAM/swap, GPU memory/power/util/temp, disk, CPU sockets/threads;
   - token-savings: config `maya-dsv4-1214.json` bands (base+peak), since epoch, all `dsv4-1214`
     daily rows through capture time; raw whole-file snapshot copied read-only to
     `live/token-savings-snapshot-2026-12-22.json`;
   - server log `/home/owner/dsv4-1214-server.log`: parse all `done:` generations (regex robust
     to current format), tokens/seconds/tok/s/reason/expert-cache hit; median/p10/p90/min/max,
     token-weighted rate, answer token+seconds medians; `ready:` count; `still starting` max;
     engine waits max/count/warning; canceled disconnects; last-24h/current-run subset;
   - engine log `/home/owner/project-maya/maya-dsv4-1214.log`: split at `loading the model`
     boundaries; parse `maya ds4 serve: request N: prompt P tokens = R reused + X read in ... ms
     (V tok/s), G generated in ... ms (T tok/s[, C conversations running]; drafts K of D kept[, DSpark ...])`;
     per segment: requests, prompt total, reused total, reuse %, read total, generated, TG median/p10/p90,
     drafts kept/drawn (and DSpark where present), max prompt + its id, example recent request,
     prompt-read medians, segments timestamps; current live segment vs earlier segments;
   - queue/status: read GET `/status` and `/metrics` if non-mutating, plus log wait lines;
   - sample raw log lines saved verbatim for typeset cards (actual captured outputs, no AI fake logs).
2. `src/recalc-gap-ep10.py` — deterministic calculations from fresh snapshot + official pricing
   source file + ep-4 power basis → `live/receipt-recompute-2026-12-22.json`.
3. `tests/verify-artifacts.py` later checks JSON schema/facts and no placeholder leftovers.

**No** restart, config change, savings reset. Capture timestamp quoted to the second.

## D2 — Official/controlled performance measurement

**Preferred gold standard:** upstream `maya.py --bench --config <cfg> --bench-wait 0` on live
tree **v1.2.35** for PP@2K/8K, decode TG (structured bench topics, greedy, thinking off, 256 tokens,
3 answers), DSpark acceptance, and config variants. This loads its own engine and requires stopping
the live server → **owner-only stop/launch window (~15–25 min downtime; agent goes dark)**. We will
NOT restart `.69` ourselves. Prepare `OWNER-RUNBOOK.md` + `src/owner-bench-ep10.py` / shell script
with exact commands, variants, rollback/relaunch, and verification. Run it only if an owner window is
provided; fill `[MEASURE]` after results. If no owner window is available, official `--bench` stays
explicitly `UNVERIFIED (not run — server not stopped)`.

**Fallback actually executed in this session (label strictly):** timed API probes on the live server,
greedy (`temperature 0`), thinking off, fixed prompts → `live/api-probes-2026-12-22.json` and
`RESULTS.md`:
- `src/bench-probe-ep10.py` run on `.69` against `127.0.0.1:8090` (or LAN), serial/quiet:
  1. **PP@~2K and ~8K:** fixed prose prompt calibrated so `usage.prompt_tokens` ≈ 2,000–2,100 and
     8,000–8,300 (actual prompt_n reported), greedy, thinking off, `max_tokens=256`, 3 repeats each.
     Capture `timings.prompt_per_second`, `prompt_n`, elapsed, TTFT-equivalent via total elapsed −
     (completion_n / predicted_per_second)? Report timings as-is; no invented TTFT.
  2. **Structured decode TG:** upstream bench-style topics (CSV parser code, photosynthesis
     explanation, HTML canvas animation), greedy, thinking off, 256 tokens, 6 answers (2×3).
     Capture `predicted_per_second`, `draft_n_accepted/draft_n`, `finish_reason`, completion_n.
  3. **Ordinary-text decode TG:** fixed plain-prose continuation/summary prompts (same ~2K/8K prose
     inputs or short prose cue), 256 tokens, 3 repeats. Capture same fields. Contrast structured vs
     ordinary; never conflate.
  4. **Context depth:** one ~64K-token and one ~256K-token prefill prompt (fixed, greedy/think off,
     max 256 tokens), then repeat the same prompt once to measure cached-reuse speed/read tokens.
     Record prompt_n, PP rate/read ms, TG, draft acceptance, elapsed. 256K runs in background; do not
     exceed 1M ctx. If a probe fails/timeouts, record failure honestly; do not invent.
  5. **Concurrency burst (live 3 slots):** launch N=3 simultaneous 256-token calls and record wall
     stagger + internal timings; then N=4 (one should queue) to show 3-slot behavior + queue wait.
     Label "live API burst on 3 slots; not engine bench".
  6. **GPU power/memory during probe:** read nvidia-smi around probe window into JSON (descriptive,
     not replacing ep-4 667 W basis).
- Every probe result labeled `LIVE API PROBE — not controlled engine bench`; script/cards quote it.

**DSpark acceptance:** structured topics + ordinary text from API timings; real-use from logs (D1/D3).

## D3 — Real-use audit from logs (fresh, same capture)

From D1 fresh capture:
- Meter: five-day real-use rows since install (Dec 16–22 as present; re-pulled, no old numbers),
  requests, uncached+cached prompt totals, cached share, output, avg per request; identify which
  days/clients drove load (opencode agent sessions etc.).
- Server log: completed generations, decode median/p10/p90/min/max, token-weighted, answer medians,
  finish reasons, expert cache hit, cold-start max, engine wait max/count, canceled disconnects.
- Engine request summaries: current segment vs earlier segment(s), requests, prompt total, reuse %,
  read tokens, generated tokens, decode median/p10/p90, DSpark kept/drawn + acceptance %,
  prompt-read rate, max prompt + id, sample real request line (verbatim), context above 512K/600K.
- Keep raw lines for terminal/log cards; quote exact request IDs/tokens/times.

## D4 — Concurrency / depth / limits

- Slots: live `/props total_slots` and config `--parallel` (observed **3**, changed today 15:46/15:50
  from Dec-21's 2) + `/status`/queue behavior + burst probe.
- Cold start: startup lines `still starting` max and `ready:` times from current logs + Dec-21
  upgrade report ready ~220 s (reference). No restart performed.
- Queue waits: max wait line in logs, warnings, live burst 4th request wait.
- Context: 1,048,576 ctx model metadata; 1M KV fit from Dec-16 install report (FP4 KV ~8.8 GiB @1M;
  do NOT reuse as fresh measurement—label reference fact or verify from current engine logs);
  real max prompt from fresh engine log; depth probe speeds at 64K/256K + cache hit reuse.
- Limits/caveats: VRAM nearly full, 3 slots vs 2,500 API concurrency, single-stream vs parallel,
  idle/bench power basis, shared rig, API probes not engine bench, no official `--bench` run.

## D5 — The Gap receipt

- Re-fetch official DeepSeek pricing page on **2026-12-22** (primary) → save full content in
  `references/deepseek-pricing-2026-12-22.md` + record URL/title/fetch date. Cross-check at least
  one independent secondary source. Verify `deepseek-flash` = DeepSeek-V4.1-Flash-1214, context,
  rates off-peak vs peak, concurrency 2,500, peak window.
- Compute same fresh meter tokens at published rates (off-peak + peak): cache hit/miss/output
  lines; formula shown in `live/receipt-recompute-2026-12-22.json`.
- Electricity: ep-4 measured 667 W bench-load / ~300 W idle, $0.15/kWh stated, GPUs-only honesty
  note; for elapsed hours since install → idle vs bench upper/lower range. Calculations, not
  invoices; rig shared.
- Gap verdict: model gap 0 (same checkpoint), local not cheaper (power ≈ API bill), what local buys
  (privacy/control/no meter), gives up (3 slots vs 2,500 concurrency; managed serving).
- Concurrency source: pricing page statement 2,500.

## Deliverables & gate

- `06-benchmarks/video-10-deepseek-v41-perf/`: BENCH-PLAN.md, RESULTS.md, RESEARCH.md,
  TITLE-OPTIONS.md, OWNER-RUNBOOK.md, live/, src/, tests/, README.md, QC-ep10-v1.md.
- Fresh `04-broll/ep10/` 1920×1080 cards/charts from captured outputs (0 overflow/overlap; Qwen/vision QC).
- Fresh `04-thumbnails/ep10/` 3 concepts 1280×720 with PIL headlines (not old concept 1).
- Fresh script `01-scripts/2026-12-22-deepseek-v41-flash-on-tesla-v100-performance.md` (~1,800–2,100
  words; install ≤45 s; performance-forward; ends with "the Gap").
- Fresh Kokoro `am_michael` VO in `03-audio/final-ep10/` natural 135–155 wpm, speed 1.0–1.15 max;
  Whisper-snapped timeline, SRT; render `05-exports/video-10-draft-v1.mp4` 1920×1080@30 H.264/AAC
  48 kHz stereo; step-8 yt-dossier QC gate then owner review gate — no upload/social/repo.
