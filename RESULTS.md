# VIDEO 10 — RESULTS (fresh capture + live API probes, 2026-12-22)

**Episode focus:** performance of DeepSeek-V4.1-Flash-1214 / Project Maya v1.2.35 on the 8× Tesla V100
home-lab rig. Everything here is freshly measured/captured for VIDEO 10 on 2026-12-22; NO VIDEO 9
capture numbers, cards, clips, or assets are reused. Old Dec-16 install and Dec-21 upgrade reports are
factual references only (version timeline, startup context, power basis).

## Evidence files

- `live/capture-2026-12-22.json` — read-only remote probe, host time **2026-12-22 16:44:49 EST**
  (`src/capture-evidence-ep10.py`, exit 0).
- `live/token-savings-snapshot-2026-12-22.json` — read-only copy of `/home/owner/project-maya/token-savings.json`.
- `live/api-probes-2026-12-22.json` — live API probes core 16:57:49–16:59:30, burst 17:01:44–17:02:07,
  depth 17:04:35–17:08:12 (`src/bench-probe-ep10.py`, exit 0, saved 17:08:12).
- `live/receipt-recompute-2026-12-22.json` — deterministic Gap calculation (`src/recalc-gap-ep10.py`, exit 0).
- `references/deepseek-pricing-2026-12-22.md` + `.html` + `deepseek-rate-limit-2026-12-22.md`
  (official, fetched 2026-12-22) and `secondary-pricing-corollary-2026-12-22.md` (Requesty, published 2026-12-15).

## D1 — Live state, version timeline, meter, logs, GPU (read-only capture)

**Live `.69` state at 16:44:49 EST:**
- `/health`: ok, engine **v1.2.35**, model `dsv4-1214`, label `DeepSeek V4.1 1214 · Maya-S`,
  max_context 1,048,576, images on, defaults temperature 1.0 / top_p 1.0 / reasoning high.
- `/v1/models`: `dsv4-1214` loaded, n_ctx 1,048,576, text+image. `/props`: **total_slots 3**.
- Git: `git describe` v1.2.35; HEAD **48e7fc22**. Peeled tag commits:
  v1.2.19 tag `cac5afaa` → commit **f8cbd3e0** (2026-12-15);
  v1.2.21 tag `d568524d` → commit **e625ac9a** (2026-12-16);
  v1.2.22 tag `838933c4` → commit **223fb900** (2026-12-17);
  v1.2.35 tag `b3eea77e` → commit **48e7fc22** (2026-12-20, commit subject "release: bump version to 1.2.35").
  Backups present: pre-v1.2.22-20261217-200241, pre-v1.2.35-20261221-193127 (and older ones).
- Config `maya-dsv4-1214.json` (mtime **2026-12-22 15:46:28 EST**): `--max-context 1048576 --tp 2
  --dspark on --cpu-threads 28 --parallel 3 --ablate ... --ablate-default off`, env
  `DS4_TP_GGUF_UNEVEN=1`. Live engine cmdline matches. **Parallel changed from 2 (Dec-21) to 3 today**:
  server log restart 15:46, `15:50:29 3 conversations at once (--parallel)`, `/props total_slots 3`.
  This is a live fact change from the kickoff's Dec-21 "2 slots" text; scripts/cards use **3 slots**.
- Rig: 2× Xeon E5-2680 v4 (28 cores/56 threads), 503 GiB RAM (23 GiB used, 461 GiB available),
  swap 2.0 GiB / 0 used, 12 TB root (5.0 T used, 47 %).
- GPUs at capture (idle, 0 %): 32 GB cards 31,992 / 32,048 / 31,990 MiB used of 32,768; 16 GB cards
  15,656 / 15,340 / 15,310 / 15,698 / 14,444 MiB of 16,384. Total used **172,478 MiB of 180,224 MiB**
  (nearly full by design); temperatures 36–42 °C; per-card draw 39.55–46.36 W, **sum 346.09 W** at
  this idle snapshot (ep-4 basis ~300 W idle; see D5).

**Usage meter `token-savings.json` (config `maya-dsv4-1214.json`, since epoch 1797479579.6127422,
Dec-16 install night; elapsed 5.74 days / 137.9 h at capture):**

| Band | Tokens | Requests |
|---|---|---|
| Input cache MISS (uncached) | 27,372,011 | — |
| Input cache HIT (cached) | 423,263,396 | — |
| **Prompt total (miss + hit)** | **450,635,407** | **1,655** |
| Output | 2,117,694 | — |

- **Cached share: 93.93 %** of prompt tokens.
- Avg per request: **272,287 prompt tokens** (272,287 = 450,635,407 / 1,655) and **1,280 output tokens**.
- Peak band all zero (base band holds all usage). Daily aggregated rows (fresh re-pull; [prompt, cached,
  output, requests] summed across clients; Dec-22 is partial at 16:44 EST):

| Day | Req | Prompt | Cached | Uncached | Cached % | Output | Clients |
|---|---|---|---|---|---|---|---|
| Dec 16 | 1 | 36 | 0 | 36 | 0.00 % | 18 | curl |
| Dec 17 | 143 | 25,988,418 | 25,155,059 | 833,359 | **96.79 %** | 154,311 | opencode 142 / curl 1 |
| Dec 18 | 0 | — | — | — | — | — | no dsv4 row (idle day) |
| Dec 19 | 211 | 28,755,270 | 11,603,679 | 17,151,591 | **40.35 %** | 343,910 | opencode 209 / web 2 |
| Dec 20 | 438 | 152,432,488 | 145,612,241 | 6,820,247 | **95.53 %** | 562,624 | opencode 425 / Python-urllib 13 |
| Dec 21 | 789 | 233,397,248 | 231,615,657 | 1,781,591 | **99.24 %** | 975,832 | opencode 754 / Python-urllib 33 / curl 2 |
| Dec 22 (partial 16:44) | 73 | 10,061,947 | 9,276,760 | 785,187 | **92.20 %** | 80,999 | opencode 33 / Python-urllib 40 |
| **Sum** | **1,655** | **450,635,407** | **423,263,396** | **27,372,011** | **93.93 %** | **2,117,694** | |

**Server log `/home/owner/dsv4-1214-server.log` (all runs since install, at capture):**
- 16,425 lines; **558 `done:` lines, 557 parsed completed generations** (1 canceled disconnect:
  `21:39:26 done: 0 tokens in 269 s (disconnect, cancel=True)`), output tokens in parsed sample 683,076.
- Finish reasons: stop 495, length 62.
- **Decode median 50.8 tok/s; p10 39.0; p90 71.5; min 1.4; max 97.2; token-weighted 39.21 tok/s.**
- Median answer **600 tokens in 17 s**.
- Expert cache hit: median **100.0 %**, min 99.5 %, max 100.0 %.
- Cold start: 4 `ready:` lines; `still starting` max **220 s** (33 lines). Latest startup log:
  `15:50:09 still starting (220 s)` → `15:50:29 ready: ... (context 1048576 tokens, images on)`.
- Queue/wait: 14 engine-wait lines; max **272 s** (21:34:51, prior run); 6 warning lines with max
  "up to 253 s"; Dec-22 startup waits 18–25 s. Current-run subset (after 15:50 ready): 52 done
  generations, decode median 44.45 / p10 22.0 / p90 66.2, tokens 67,123.
- Parallelism log: `19:46:22 2 conversations at once (--parallel)` (v1.2.35 prior run Dec-21);
  `15:50:29 the engine's places: 1 -> 3 (0 in use)` / `3 conversations at once (--parallel)` (current).
- Raw sample line: `16:44:33 [maya] done: 7204 tokens in 122 s (61.2 tok/s) (stop, cancel=False), expert cache 100.0% hit`.

**Engine request-summary log `/home/owner/project-maya/maya-dsv4-1214.log` (at capture):**
6 model-load segments; summary lines in segments 4, 5, 6 (871 requests, 0 unmatched lines):

| Segment | Requests | Prompt tokens | Reused | Reuse % | Generated | Decode median (p10–p90) | Drafts kept/drawn (%) | DSpark kept/drawn (%) | Max prompt (req) |
|---|---|---|---|---|---|---|---|---|---|
| 4 (v1.2.22 era) | 457 | 119,708,784 | 119,036,034 | **99.44 %** | 530,536 | **49.6** (38.08–70.71) | 313,555 / 449,105 = **69.82 %** | 286,662 / 410,063 = **69.91 %** | **631,513** (#456) |
| 5 (prior v1.2.35 run, 2 slots) | 362 | 113,734,586 | 112,579,886 | **98.98 %** | 461,624 | **52.27** (39.87–71.34) | 290,016 / 389,645 = **74.43 %** | 268,434 / 357,918 = **75.00 %** | **648,242** (#341) |
| 6 (current run, 3 slots, since 15:46) | 52 | 10,060,354 | 9,276,497 | **92.21 %** | 67,123 | **44.42** (22.04–66.20) | 37,782 / 52,060 = **72.57 %** | 33,079 / 46,182 = **71.63 %** | **676,063** (#32) |
| **All summary segments** | **871** | **243,503,724** | **240,892,417** | **98.93 %** | **1,059,283** | per segment above | **641,353 / 890,810 = 72.00 %** | **588,175 / 814,163 = 72.24 %** | **676,063** |

- Context depth in real logs: **657 requests ≥100K prompt tokens; 166 requests ≥512K**; max
  **676,063 tokens** (fresh, exceeds the Dec-21 max 631,513).
- Current-run max-prompt request line (verbatim, #32):
  `maya ds4 serve: request 32: prompt 676063 tokens = 675715 reused + 348 read in 3585 ms (97.1 tok/s), 2577 generated in 38926 ms (66.20 tok/s, 0 conversations running; drafts 2043 of 2304 kept, DSpark 513 of 737)`
  → 99.95 % of the prompt reused, 348 uncached tokens read in 3.585 s, then 2,577 tokens generated at
  66.20 tok/s; combined draft kept 2,043/2,304 (88.67 %), explicit DSpark 513/737 (**69.61 %**).
- Prompt-read rate on requests reading >500 fresh tokens (`pp_median_read_gt500`): segment 4 median
  413.6 tok/s, segment 5 463.0, segment 6 876.5 (current run includes larger 100K+ prompts, ~1,000 tok/s).

## D2 — Performance measurements: LIVE API PROBES (not controlled engine bench)

**Label mandatory:** all numbers below are from timed HTTP API calls on the live `.69` server
(Maya v1.2.35, model dsv4-1214, config `--parallel 3`, DSpark on, greedy `temperature 0`, thinking off
`reasoning_effort none` + `enable_thinking false`, `max_tokens 256`). They are **live API probes, NOT
controlled engine bench numbers** from `maya.py --bench`. No server stop/restart was performed. The
official controlled bench remains **UNVERIFIED (not run)**; owner runbook is `OWNER-RUNBOOK.md`.

### Raw probe table (fresh, 2026-12-22)

| Measurement | n | Median | Range | Draft accepted / drawn (%) | Notes |
|---|---|---|---|---|---|
| **Prompt read PP @ ~2K** (cold prompts) | 3 | **660.9 tok/s** | 660.8–661.2 | 325 / 424 = **76.65 %** | prompt_n 2047 each; `cached_tokens=0` (unique openings) |
| **Prompt read PP @ ~8K** (cold prompts) | 3 | **1,085.0 tok/s** | 1084.7–1086.9 | 345 / 427 = **80.80 %** | prompt_n 8191 each; `cached_tokens=0` |
| **Decode TG — structured bench topics** | 6 | **74.6 tok/s** | 57.3–85.0 | 1,059 / 1,235 = **85.75 %** | official bench-style topics (CSV parser code, photosynthesis, HTML canvas); 256-token answers; topics 1&3 ~74–85, topic 2 ~57–58 |
| **Decode TG — ordinary narrative text** | 3 | **40.1 tok/s** | 39.1–41.2 | 195 / 268 = **72.76 %** | plain prose prompts; answers 213–256 tokens |
| **Decode TG — ordinary summary answers** (from PP runs) | 6 | **47.55 tok/s** | 44.8–53.3 | 670 / 851 = **78.73 %** | summary prose over 2K/8K synthetic article; answers 162–256 tokens |
| **Decode TG — ordinary pooled** (narrative + summary) | 9 | **45.5 tok/s** | 39.1–53.3 | 865 / 1,119 = **77.30 %** | honest ordinary-text decode figure for this episode |
| **Context depth 64K — cold read** | 1 | PP **1,754.8**; TG **52.9** tok/s | — | 151 / 183 = 82.51 % | prompt_n 65,535; prompt_ms 37,346.4; wall 42.24 s; completion 256 |
| **Context depth 64K — repeat cache hit** | 1 | 1 uncached token in **37.8 ms**; TG **52.0** tok/s | — | 147 / 175 = 84.0 % | cache_n / usage cached **65,534** of 65,535; wall 5.00 s |
| **Context depth 256K — cold read** | 1 | PP **1,672.3**; TG **46.4** tok/s | — | 133 / 166 = 80.12 % | prompt_n 262,143; prompt_ms 156,757.1; wall 162.42 s; completion 256 |
| **Context depth 256K — repeat cache hit** | 1 | 1 uncached token in **37.9 ms**; TG **43.1** tok/s | — | 72 / 90 = 80.0 % | cache_n / usage cached **262,142** of 262,143; wall 3.92 s; completion 162 |

### Concurrency burst on live 3 slots (also live API probes)

| Burst | Slots | Result |
|---|---|---|
| **3 simultaneous 256-token calls** | 3 | All three ran concurrently with ~0.01–0.22 s startup wait. Per-request decode: **25.6, 25.4, 41.4 tok/s** (median **25.6**); completions 224 / 256 / 256; wall 9.24 / 10.31 / 6.88 s. Wall-clock aggregate ≈ **71.4 tok/s** (736 tokens / 10.31 s) — about the same aggregate as one solo structured request (74.6), NOT 3× throughput. |
| **4 simultaneous 256-token calls** | 3 | First three ran concurrently: TG **26.5, 23.1, 41.3**; 4th queued and waited ≈ **6.47 s** (wall 10.03 s vs internal 3.56 s; server log `17:02:04 this request waited 6 s for the engine`), then decoded **35.6 tok/s** (119 tokens, stop). Overall wall span 11.22 s for 887 tokens ≈ 79.0 tok/s aggregate. |

Interpretation: the live server exposes 3 slots but they share the same 8 GPUs; slots add concurrency
capacity (parallel requests/tool calls), not 3× aggregate decode speed. A 4th request queues.

### GPU / load notes
- Probes ran against the live rig only; no extra GPU sampler was installed. D1 idle memory/power above
  is the authoritative fresh GPU snapshot. The engine log request lines for probe IDs confirm
  `conversations running` values 0–2 during bursts (live 3-slot engine). Probe traffic added to logs/meter
  after the 16:44 capture snapshot, so D1 meter numbers are pre-probe.

## D3 — Real-use performance audit (fresh logs)

- **Five-day real workload:** 1,655 requests; 450.6 M prompt tokens (93.93 % cached); 2.12 M output
  tokens; elapsed 5.74 days / 137.9 h since Dec-16 install night. Daily traffic peaked Dec-21
  (789 requests, 99.24 % cached). Dec-19 is the outlier at 40.35 % cached (fresh/uncached reading day).
- **Server-log decode across real generations:** median **50.8 tok/s** (p10 39.0 / p90 71.5), median
  answer 600 tokens in 17 s; expert cache 99.5–100 % (median 100 %).
- **Engine summaries:** 871 logged requests, 98.93 % prompt reuse overall, 1.06 M generated tokens;
  DSpark explicit acceptance 72.24 % (prior segments 4–5 combined 72.27 %, current 71.63 %); per-segment decode
  medians 49.6 / 52.27 / 44.42 tok/s. Fresh max prompt seen: 676,063 tokens (#32).
- **Representative real request #32:** 676,063 prompt = 675,715 reused + 348 read in 3.585 s (97.1 tok/s),
  then 2,577 generated in 38.926 s (66.20 tok/s), drafts 2,043/2,304 kept, DSpark 513/737 kept.
- **Long engine wait:** max 272 s observed (Dec-21 prior run) while a slot read a long prompt; queue warning
  up to 253 s; one canceled disconnect (0 tokens in 269 s). Current Dec-22 startup waits 18–25 s.

## D4 — Concurrency, cold start, depth, limits

- **Slots:** live `/props` **total_slots 3**; config `--parallel 3` (mtime 15:46:28 today); server log
  `15:50:29 3 conversations at once (--parallel)`; Dec-21 prior run logged 2 conversations. This episode
  must say 3 slots live — the kickoff's 2-slot line is stale (re-verified).
- **Cold start:** startup `still starting` max **220 s**, ready at 15:50:29 after restart 15:46 today;
  no restart was done by the agent. Dec-21 upgrade report ready ~220 s (reference corroboration).
- **Queue waits:** real log max 272 s, warnings max 253 s; live 4th-of-4 burst waited ~6.47 s.
- **Context:** model context 1,048,576 tokens; live engine reports `kv fp4`, resident 1,048,576, 517 CPU/RAM
  experts; fresh max prompt 676,063 tokens (166 logged requests ≥512K). Depth probes: 64K cold read 37.35 s
  at 1,754.8 tok/s then 37.8 ms cached; 256K cold read 156.8 s at 1,672.3 tok/s then 37.9 ms cached.
  Dec-16 install report reference: FP4 KV ~8.8 GiB upper bound at 1M across 8 GPUs; not re-measured here.
- **VRAM:** 172,478 / 180,224 MiB used at capture (tight by design); RAM 461 GiB available; no swap pressure.

## D5 — The Gap receipt (fresh official pricing + fresh meter + ep-4 power basis)

Official DeepSeek pricing re-fetched **2026-12-22** (`references/deepseek-pricing-2026-12-22.md`):
- `deepseek-flash` is served by **DeepSeek-V4.1-Flash-1214** (same checkpoint as local rig); 1M context,
  384K max output, vision supported, thinking modes both.
- Off-peak per 1M tokens: cache hit **$0.003**, cache miss **$0.15**, output **$0.60**.
- Peak = exactly 2×: **$0.006 / $0.30 / $1.20**. Peak hours 01:00–04:00 & 06:00–10:00 UTC Mon–Fri
  (excluding Chinese public holidays).
- Concurrency limit **2,500** (official pricing footnote + official Rate Limit & Isolation page
  re-fetched 2026-12-22: 2,500 concurrent `deepseek-flash` requests per account; HTTP 429 above limit).

Recompute on fresh D1 bands (`live/receipt-recompute-2026-12-22.json`; calculations, NOT invoices):

| Line | Off-peak | Peak |
|---|---|---|
| Cache-hit input: 423,263,396 × $0.003/M | $1.2698 | $2.5396 |
| Cache-miss input: 27,372,011 × $0.15/M | $4.1058 | $8.2116 |
| Output: 2,117,694 × $0.60/M | $1.2706 | $2.5412 |
| **Same tokens on DeepSeek API** | **$6.65** | **$13.29** |

Electricity for the same **137.9 h** window using **ep-4 measured GPU wall power** (667 W bench-load;
~300–323 W idle; **$0.15/kWh stated**, GPUs-only, excludes CPU/RAM/fans):
- Idle ~300 W: **$6.20** (live D1 idle snapshot 346.09 W GPUs-only → **$7.16** sensitivity).
- Bench-load 667 W: **$13.79**.
- Note: ep-4 also recorded 877 $/yr at 667 W × 8760 h × $0.15/kWh (GPUs-only).

**The Gap (honest):**
- Model gap = **0** — the local open checkpoint and official paid API `deepseek-flash` are the same
  DeepSeek-V4.1-Flash-1214 checkpoint.
- Local hosting is **NOT cheaper**: power over 137.9 h (~$6.20 idle to $13.79 bench-load; $7.16 at live
  idle snapshot) brackets the API calculation ($6.65 off-peak / $13.29 peak). Calculations, not invoices;
  rig shared; GPUs-only power excludes host CPU/RAM/fans; $0.15/kWh is stated.
- What local buys: privacy (nothing leaves the building), control, no per-token meter, fixed hardware.
  What local gives up: **3 slots vs 2,500 published API concurrency**; managed serving; vendor scale.
- Paid API throughput/latency was **NOT measured** → no claim that local is faster or slower than the
  hosted API. Local measured performance stands on its own: ~51 tok/s real-use median decode,
  ~74.6 structured, ~45.5 ordinary, ~660 PP@2K / ~1,085 PP@8K, ~1,672–1,755 deep-prompt read,
  37.8 ms cached repeat at 256K.

## Provenance checklist / unresolved items

- Fresh D1 meter/logs: `live/capture-2026-12-22.json`, `live/token-savings-snapshot-2026-12-22.json`.
- Fresh D2 probes: `live/api-probes-2026-12-22.json`, run 16:57–17:08 by `src/bench-probe-ep10.py`.
- Fresh D5 pricing: official files fetched 2026-12-22 + Requesty secondary (Dec-15) + ep-4 power basis.
- **UNVERIFIED:** official `maya.py --bench --config ...` controlled engine bench on v1.2.35 was not
  run (requires server stop/owner window; agent did not restart `.69`). `OWNER-RUNBOOK.md` prepared.
- **UNVERIFIED:** paid DeepSeek API throughput/latency; price page only. Vendor benchmark scores not
  re-run. Dec-16 KV memory figure is reference, not fresh measurement.
- Capture time 16:44 precedes probe traffic; meter/logs move with every request. Quote timestamps.
