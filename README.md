# Video 10 benchmarks — DeepSeek-V4.1-Flash-1214 performance on 8× Tesla V100 (Project Maya v1.2.35)

VIDEO 10: **"How Fast Is DeepSeek-V4.1-Flash on Tesla V100? I Measured Everything"** (13:55, 1920×1080@30).
A performance episode, not an install tutorial: prompt reading, decode speed, cache reuse, concurrency,
cold starts, and 5.74 days of real traffic on an 8× Tesla V100 home-lab rig (3×32GB + 5×16GB = 176GB VRAM,
503GB RAM; 2× Xeon E5-2680 v4, 56 threads) running **Project Maya v1.2.35** with **DeepSeek-V4.1-Flash-1214**
(`dsv4-1214`, 1,048,576 context, text+image, **3 live slots**).

Everything here is fresh for VIDEO 10, captured/measured on **2026-12-22**. All measurements are read-only
captures or live HTTP API probes. No server restart/reconfigure was performed by the agent.

## Headline measurements

| Measurement | Fresh value | Label |
|---|---|---|
| Prompt reading PP @ ~2K cold | **660.9 tok/s** median (660.8–661.2), prompt_n 2047, n=3 | live API probes (temp 0, thinking off, 256-token cap) — NOT controlled engine bench |
| Prompt reading PP @ ~8K cold | **1,085.0 tok/s** median (1,084.7–1,086.9), prompt_n 8191, n=3 | live API probes |
| Depth 64K / 256K cold | PP 1,754.8 @65,535 tok (37.35 s); PP 1,672.3 @262,143 tok (156.8 s) | live API probes |
| Depth cached repeat | 65,534 / 262,142 tokens cached; 37.8 / 37.9 ms read | live API probes |
| Structured decode | **74.6 tok/s** median (57.3–85.0), draft acceptance 85.75% (1,059/1,235), n=6 | live API probes |
| Ordinary text decode | **45.5 tok/s** pooled median (39.1–53.3), drafts 77.3% (865/1,119), n=9 | live API probes |
| Real-use decode (server log) | **50.8 tok/s** median; p10 39.0 / p90 71.5; 557 parsed generations | read-only capture 16:44:49 EST |
| Real-use DSpark | 72.24% explicit DSpark (588,175/814,163); all drafts 72.00% | engine summaries 871 requests |
| Token meter (since Dec-16 install night) | 1,655 requests; **450,635,407 prompt**; 423,263,396 cached (**93.93%**); 2,117,694 output; 5.74 days / 137.9 h | read-only capture |
| Real max prompt | **676,063 tokens** (#32); 657 logged requests ≥100K; 166 ≥512K | engine request-summary log |
| Cold start / waits | cold start 220 s (15:46 restart → 15:50:29 ready); max real engine wait 272 s; cancel 0 tokens/269 s | server log |
| Concurrency burst on 3 slots | req TG 25.6 / 25.4 / 41.4, aggregate ≈71.4 tok/s vs solo 74.6; 4th waited ≈6.5 s then 35.6 | live API probes |
| the Gap receipt | same fresh tokens API **$6.65 off-peak / $13.29 peak**; electricity **$6.20 idle (~300 W) / $13.79 bench (667 W)**; live idle snapshot 346.09 W → $7.16 | calculations, not invoices; official pricing fetched 2026-12-22; GPUs-only power basis |

**Model gap = 0:** local pack is DeepSeek-V4.1-Flash-1214 and official DeepSeek API `deepseek-flash` is
documented as served by the same DeepSeek-V4.1-Flash-1214 checkpoint. **Local is NOT cheaper:** power brackets
the API calculation; **3 local slots vs 2,500 published API concurrency**. Paid API throughput/latency was not
measured. Official `maya.py --bench` controlled engine bench was NOT run (needs server stop/owner window);
those numbers remain UNVERIFIED. Owner runbook + script are included here for reproduction; the agent did not
execute it.

## Contents

- `BENCH-PLAN.md` — fresh plan (D1 read-only capture, D2 official bench fallback to live API probes, D3 logs audit, D4 limits, D5 Gap receipt).
- `RESULTS.md` — full fresh results with labels, daily rows, logs, probes, concurrency, Gap receipt.
- `RESEARCH.md` — dated sources and conflicts/caveats.
- `QC-ep10-v1.md` — Step-8 yt-dossier QC hard gate verdict, fix log, quoted Qwen/Whisper/Dossier evidence, audio levels, SRT audit.
- `chapter-timestamps.md` — measured timeline chapter stamps (used in the YouTube description).
- `live/` — sanitized raw captures: `capture-2026-12-22.json`, token-savings snapshot, `api-probes-2026-12-22.json`, Gap calculation, timeline, transcripts/captions/dossier, Whisper round-trip diff, audio/package QC, logs.
- `src/` — capture/probe/receipt/Gap/Whisper/SRT scripts + `owner-bench-ep10.sh` (owner-only official bench runbook script; not executed by agent; syntax-checked).
- `references/` — official DeepSeek pricing + rate-limit pages fetched 2026-12-22 and independent Requesty secondary corroboration.
- `qc/` — SRT audit, VO chunk manifest, Qwen frame-sheet manifest.

## Method / honesty

- Synthetic numbers are **live API probes** on the live v1.2.35 server: greedy (`temperature 0`), thinking off, fixed prompts, `max_tokens 256`, DSpark on. They are labeled **NOT** controlled engine bench.
- Real-use numbers come from read-only captures of `/home/owner/project-maya/token-savings.json`, server log, and engine request-summary log at 16:44:49 EST on 2026-12-22; meter/logs move with traffic and numbers are timestamped.
- Live config had `--parallel 3` → `/props total_slots 3` (changed 2026-12-22 15:46 EST). Dec-21's 2-slot state is history only.
- Cost figures are calculations, not invoices: fresh meter token bands × official DeepSeek rates; electricity = 137.9 h × ep-4 measured GPU wall power (667 W bench / ~300–323 W idle) × stated $0.15/kWh, GPUs-only (excludes CPU/RAM/fans); rig shared.
- Official `maya.py --bench` on v1.2.35: **UNVERIFIED** (not run; server left live). Paid API throughput: **UNVERIFIED**.

## License / attribution

Channel: Douglas AI - GNG Globetech. Watch the video: https://youtu.be/9Tj8rUmAUzs
Measurements and docs in this repo are provided for transparency/reproduction.
Official vendor pricing text is quoted with source URL and fetch date.
