# VIDEO 10 — RESEARCH.md (dated sources, fresh checks 2026-12-22)

Episode: performance of DeepSeek-V4.1-Flash-1214 / Project Maya v1.2.35 on the 8× Tesla V100 home lab
(176 GB VRAM, 503 GiB RAM). Paid counterpart: DeepSeek official API `deepseek-flash`, which serves the
same DeepSeek-V4.1-Flash-1214 checkpoint.

## Source table

| URL / path | title | date / version | supports |
|---|---|---|---|
| https://api-docs.deepseek.com/quick_start/pricing (saved `references/deepseek-pricing-2026-12-22.md` + `.html`) | Models & Pricing — DeepSeek API Docs | fetched **2026-12-22** | `deepseek-flash` MODEL VERSION = **DeepSeek-V4.1-Flash-1214**; context 1M; max output 384K; vision ✓; thinking both modes; off-peak cache hit $0.003/M, miss $0.15/M, output $0.60/M; peak exactly 2x ($0.006/$0.30/$1.20); peak hours 01:00–04:00 & 06:00–10:00 UTC Mon–Fri excluding Chinese public holidays; concurrency limit 2500; legacy aliases routed to 1214 at Flash price; prices may change |
| https://api-docs.deepseek.com/quick_start/rate_limit (saved `.md`) | Rate Limit & Isolation — DeepSeek API Docs | fetched **2026-12-22** | account-level concurrency limit: `deepseek-flash` **2500**, `deepseek-v4-pro` 500; request counts from send to complete; exceeding limit returns HTTP 429; capacity expansion request possible at no extra cost |
| https://www.requesty.ai/blog/deepseek-v4-1-flash-1214 (notes `references/secondary-pricing-corollary-2026-12-22.md`) | "DeepSeek V4.1 Flash 1214: pricing, API access and what changed" — Daniel Van den Berghe | published/updated 2026-12-15 (secondary) | independent corroboration: off-peak $0.15 / $0.003 / $0.60, peak $0.30 / $0.006 / $1.20; `deepseek-flash` routes to 1214; 2,500 concurrent `deepseek-flash`; 1M ctx / 384K output; MIT weights; vendor-reported benchmark scores (secondary, not used as local performance) |
| `06-benchmarks/video-10-deepseek-v41-perf/live/capture-2026-12-22.json` + `live/token-savings-snapshot-2026-12-22.json` (host capture 2026-12-22 16:44:49 EST) | fresh read-only .69 capture | 2026-12-22, v1.2.35, dsv4-1214 | live health/model/context; config `--parallel 3` + `/props total_slots 3` (changed 15:46 today); tag commits f8cbd3e0/e625ac9a/223fb900/48e7fc22; meter 1,655 req / 450,635,407 prompt / 93.93% cached / 2,117,694 output; daily rows; server log 557 parsed / decode median 50.8 / p10 39.0 / p90 71.5 / expert cache 100% median / cold start 220 s / max wait 272 s; engine summaries 871 req / 98.93% reuse / DSpark 72.24% / max prompt 676,063; GPU 172,478 MiB used, idle sum 346.09 W |
| `live/api-probes-2026-12-22.json` (probes 2026-12-22 16:57–17:08) | fresh live API probes | 2026-12-22, v1.2.35, temp 0, thinking off, 256 tokens | PP@2K 660.9, PP@8K 1085.0; structured decode 74.6 median / 85.75% drafts; ordinary pooled 45.5 median / 77.3% drafts; depth 64K PP 1754.8 + 37.8 ms cache repeat; depth 256K PP 1672.3 + 37.9 ms repeat; 3-slot burst per-request 25.6/25.4/41.4 + 4th wait ~6.47 s. **Label: live API probes, NOT controlled engine bench** |
| `06-benchmarks/video-04/RESULTS.md` + `01-scripts/2026-12-01-watch-this-before-buying-a-tesla-v100-in-2026.md` | VIDEO 4 results/script + ep-4 power measurement | window 2026-12-03; script 2026-12-01 | 8-card mixed rig measured power: 667 W avg during bench (GPUs-only wall measurement, excludes CPU/RAM/fans); idle ~300–323 W stated; $0.15/kWh stated not measured; 877 $/yr at bench power (calculation) |
| `06-benchmarks/video-09/references/maya-v121-install/REPORT.md` + `maya-v1235-upgrade/REPORT.md` | install / upgrade reports | 2026-12-16 / 2026-12-21 | factual references only: rig 2× Xeon / 503 GiB / 8× V100 176 GB; Dec-16 install day v1.2.21, model pack Maya-S; Dec-21 upgrade v1.2.22→v1.2.35; ready ~220 s; FP4 KV ~8.8 GiB @1M (reference, not fresh measurement); no VIDEO 9 numbers reused |

## Conflicts / caveats / unverified

- **Slots conflict — resolved by live state.** Kickoff repeated Dec-21's "2 slots"; fresh `/props`,
  config mtime 15:46:28 EST, cmdline, and server log `15:50:29 3 conversations at once (--parallel)`
  show the live server now has **3 slots**. Script/cards use 3; only historical prior-run log lines
  (Dec-21 19:46:22 `2 conversations`) mention 2.
- **Controlled engine bench:** official `maya.py --bench --config ...` on v1.2.35 was **NOT run** —
  requires stopping the live server (owner window ~15–25 min, agent goes dark). All D2 numbers are
  **live API probes, not controlled engine bench**; runbook prepared (`OWNER-RUNBOOK.md`). Gold-standard
  official bench numbers remain UNVERIFIED.
- **Paid API throughput/latency:** UNVERIFIED — not measured. Only published pricing, model identity,
  context/output limits and concurrency (2,500) are sourced. No claim that local is faster/slower than
  hosted API.
- **Probe prompt caveats:** PP probes use synthetic repeated prose with unique cold openings (cached=0);
  structured topics are upstream bench-style topics (CSV parser code, photosynthesis, HTML canvas);
  ordinary narrative prompts are plain prose. `temperature 0`, thinking off, 256-token cap. Real-use
  server defaults are temperature 1.0, reasoning effort high — so real traffic decode (median 50.8)
  includes thinking/sampling effects and is not identical to greedy probes.
- **DSpark acceptance definitions:** probe timings `draft_n_accepted/draft_n` (all drafts) give 85.75%
  structured, 77.3% ordinary pooled; engine log separates `drafts kept/drawn` (72.00%) and explicit
  `DSpark kept/drawn` (72.24%). Sample request #32 shows DSpark 513/737 (69.61%) but all drafts kept
  2,043/2,304 (88.67%). Report the field used; never conflate.
- **Cost figures are calculations, not invoices:** API bill = same fresh token bands × official rates.
  Electricity = 137.9 h × ep-4 measured 667 W bench / ~300 W idle × stated $0.15/kWh, GPUs-only
  (excludes CPU/RAM/fans). Live idle snapshot 346.09 W → $7.16 sensitivity. Rig shared for other channel
  work; API bill excludes any cache-write/storage/other fees not on pricing page; official page says
  prices may change. Peak schedule: 01:00–04:00 and 06:00–10:00 UTC Mon–Fri excluding Chinese holidays;
  all other hours off-peak.
- **Model gap:** 0 because local pack is DeepSeek-V4.1-Flash-1214 and official `deepseek-flash` is
  documented as served by DeepSeek-V4.1-Flash-1214. Local label `dsv4-1214` from `/health`.
- **Meter snapshot timing:** captured 16:44:49 EST before probe traffic; later probe/session requests
  grow the meter/logs. Quote timestamp; do not present as final end-of-day totals.
- **Backgrounds / thumbnail scenes:** fresh MOSS-Image t2i on .37 (seeds 2026122201/02/03), Qwen PASS on
  raw scenes and final PIL composites; prompts exclude readable text/logos; conceptual hardware scenes
  were prompted unbranded and Qwen confirmed no readable pseudo-text. V100 branding is carried only by
  the title/script/cards, not invented on the generative hardware.
- **Install/workflow beat limit:** ≤45 s; version timeline shown once as a clean card; performance
  chapters do not narrate install-day versions.

## Falsifiers / what would change conclusions

- A controlled `maya.py --bench` run on v1.2.35 could shift PP/TG medians (especially 2K/8K read rates
  and structured decode) — runbook results should replace/augment D2 with new timestamp and label.
- A measured paid-API throughput test would be needed to compare hosted speed/latency; not done.
- If official pricing changes after 2026-12-22, re-fetch rates; page states prices may vary.
- If the rig is operated at different power states than ep-4 667 W / ~300 W, electricity range shifts
  (live 346 W idle snapshot gives $7.16 instead of $6.20).
