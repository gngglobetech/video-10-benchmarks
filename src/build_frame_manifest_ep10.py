#!/usr/bin/env python3
"""Build Qwen frame-sheet manifest from measured timeline + yt-dossier frame timestamps."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
QC = PACK / "qc"
FINAL = HERE.parents[2] / "05-exports" / "video-10-draft-v1.mp4"

DESC = {
    "title-coldopen": "Title card 'How Fast Is DeepSeek-V4.1-Flash on Tesla V100? I Measured Everything.' + rig chips (fresh 2026-12-22 measurements).",
    "coldopen-rig": "Rig diagram + WHAT I ACTUALLY MEASURED list: 8x V100 176GB, 503GB RAM, DeepSeek-V4.1-Flash-1214, Maya v1.2.35, PP 660.9/1,085.0, decode 74.6/45.5, cache 93.93%, 3 slots, 220s/272s, 1,655 req.",
    "method-harness": "HARNESS DISCLOSURE: OFFICIAL ENGINE BENCH NOT RUN/UNVERIFIED; LIVE API PROBES greedy temp0 thinking off 256 tokens; REAL-USE LOGS capture 16:44:49 EST.",
    "version-timeline": "ONE CLEAN VERSION STORY: model DeepSeek-V4.1-Flash-1214 (API deepseek-flash same); timeline v1.2.19 f8cbd3e0 Dec15 -> v1.2.21 e625ac9a Dec16 MODEL INSTALLED -> v1.2.22 223fb900 Dec17 -> v1.2.35 48e7fc22 tag Dec20 running since Dec21 CURRENT.",
    "pp-bars": "PROMPT READING: cold prompt reads ~2K 660.9 tok/s (2047 tokens), ~8K 1,085.0 tok/s (8191 tokens), live API probes not engine bench.",
    "pp-cold-cost": "DEPTH: 64K 65,535 tokens cold 1,754.8 tok/s 37.35s / repeat 37.8 ms cache_n 65,534; 256K 262,143 tokens cold 1,672.3 tok/s 156.8s / repeat 37.9 ms cache_n 262,142.",
    "decode-struct": "DECODE STRUCTURED: 74.6 tok/s median (57.3-85.0), topics CSV 74.6/photo 57.6/HTML 84.0, draft acceptance 85.75% (1,059/1,235).",
    "decode-ordinary": "DECODE ORDINARY TEXT: pooled 45.5 tok/s (39.1-53.3), narratives 40.1, summaries 47.6, draft acceptance 77.3% (865/1,119), structured ~1.6x ordinary.",
    "decode-log": "REAL TRAFFIC DECODE: verbatim server-log lines 16:44:33/38/45, 557 parsed, median 50.8 tok/s p10 39.0 p90 71.5, cache 99.5-100%; DSpark 72.24%, sample #32 DSpark 513/737 69.61% vs all drafts 88.67%.",
    "meter-cache": "TOKEN-SAVINGS METER: prompt 450,635,407; cached 423,263,396=93.93%; uncached 27,372,011=6.07%; output 2,117,694; 1,655 req; avg 272,287 prompt/1,280 output; 5.74d/137.9h.",
    "log-request32": "ONE REAL REQUEST #32 verbatim engine log: prompt 676063 = 675715 reused + 348 read 3585 ms (97.1 tok/s), 2577 generated 38926 ms (66.20 tok/s), drafts 2043/2304, DSpark 513/737; 99.95% cached.",
    "cache-ms": "CACHED REPEAT: 64K repeat 37.8 ms cache_n 65,534/65,535; 256K repeat 37.9 ms cache_n 262,142/262,143; cold 37.35s/156.8s; TG 52.9/52.0 and 46.4/43.1; repeat wall 5.00s/3.92s.",
    "daily-table": "DAILY TRAFFIC TABLE: Dec16 1/0.0%; Dec17 143/96.8%; Dec18 0; Dec19 211/40.4%; Dec20 438/95.5%; Dec21 789/99.2%; Dec22* 73/92.2% partial; TOTAL 1,655 req/450,635,407 prompt/93.93%/2,117,694 output.",
    "engine-summary": "ENGINE SUMMARIES + CONTEXT DEPTH: 871 logged requests, 98.93% reused (240,892,417/243,503,724), 1,059,283 generated, TG medians 49.6/52.27/44.42, DSpark 72.24%; 657 >=100K, 166 >=512K, max 676,063 tokens.",
    "limits-log": "REAL LIMITS verbatim lines: cancel 0 tokens/269s, wait 272s, warning 253s, still starting 220s, ready 15:50:29; tiles max wait 272s, warning 253s, cold start 220s, canceled 0 tok/269s.",
    "slots-concurrency": "CONCURRENCY 3 LIVE SLOTS: --parallel 3, total_slots 3, 3 conversations at once; 3 slots x 8 GPUs; burst solo 74.6, req1 25.6/req2 25.4/req3 41.4, aggregate 71.4 tok/s; 4th waited ~6.5s then 35.6 tok/s; API 2,500.",
    "limits-board": "SYSTEM LIMITS: VRAM 172,478/180,224 MiB=95.7%=168.4/176.0 GiB; RAM 461 GiB available; swap 0; ctx 1,048,576 KV fp4; served 676,063; FP4 KV ~8.8 GiB reference; 2,500 API concurrency.",
    "caveats-method": "CAVEATS 1: official engine bench NOT RUN/UNVERIFIED; live API probes greedy temp0 thinking off 256 tokens not engine bench; real defaults temp1.0/top_p1.0/reasoning high, 50.8 median includes thinking/sampling.",
    "caveats-limits": "CAVEATS 2: power basis ep4 667W bench/~300-323W idle, $0.15/kWh stated GPUs only; meter moves capture 16:44:49 EST partial; paid API throughput UNVERIFIED; depth prompts synthetic repeated paragraphs; only measured this box.",
    "gap-pricing": "THE GAP PRICING: deepseek-flash = DeepSeek-V4.1-Flash-1214 (same checkpoint); rates per 1M off-peak/peak: hit $0.003/$0.006, miss $0.15/$0.30, output $0.60/$1.20; same fresh tokens hit $1.27 + miss $4.11 + out $1.27 = $6.65 off-peak/$13.29 peak.",
    "gap-receipt": "THE GAP RECEIPT: API off-peak $6.65, peak $13.29; power idle ~300W $6.20, bench 667W $13.79, live idle 346.09W $7.16; 137.9 h; calculations not invoices; GPUs only; power brackets API bill -> NOT cheaper.",
    "gap-endcard": "THE GAP VERDICT: Model gap 0 (same checkpoint); local performance 50.8 real/74.6 structured/1,085 PP@8K/served 676,063; buys privacy/control/no meter; gives up 3 slots vs 2,500 API concurrency; paid API throughput UNVERIFIED; Cheaper NO; Same model YES; 'That is the Gap.'",
}


def main() -> None:
    tl = json.loads((LIVE / "timeline-ep10.json").read_text(encoding="utf-8"))
    dur = float(
        json.loads(
            subprocess.check_output(
                [
                    "ffprobe",
                    "-v",
                    "error",
                    "-show_entries",
                    "format=duration",
                    "-of",
                    "json",
                    str(FINAL),
                ]
            )
        )["format"]["duration"]
    )
    segs = tl["card_segments"]

    def card_at(t: float) -> dict | None:
        for s in segs:
            if s["t0"] <= t < s["t1"]:
                return s
        return segs[-1] if t >= segs[-1]["t0"] else None

    frames = []
    for i in range(1, 17):
        t = int((i - 0.5) * dur / 16)
        seg = card_at(t)
        frames.append(
            {
                "index": i,
                "t": t,
                "card": seg["card"] if seg else None,
                "desc": DESC.get(seg["card"], "") if seg else "",
            }
        )
    items = []
    for si in range(4):
        tiles = frames[si * 4 : (si + 1) * 4]
        mapping = "; ".join(
            f"{['top-left', 'top-right', 'bottom-left', 'bottom-right'][j]} frame {f['index']} @ {f['t'] // 60:02d}:{f['t'] % 60:02d} -> expected card '{f['card']}': {f['desc']}"
            for j, f in enumerate(tiles)
        )
        items.append(
            {
                "name": f"frame-sheet-{si + 1}",
                "image": f"/home/owner/ep10-qc/render-sheets/sheet-{si + 1}.png",
                "prompt": (
                    "You are an independent vision reviewer for 4-frame sheets extracted from the FINAL 1920x1080@30 render "
                    "of VIDEO 10 draft v1 (How Fast Is DeepSeek-V4.1-Flash on Tesla V100? I Measured Everything, ~13:53). "
                    "Each 1920x1080 sheet has FOUR 960x540 frames from the 1920x1080 render (top-left, top-right, bottom-left, bottom-right). "
                    f"Tile map for this sheet: {mapping}. "
                    "Return VERDICT: PASS or VERDICT: FAIL on the first line, then one line for this sheet PASS/FAIL with defects by tile. "
                    "Check ONLY what is visible: every tile shows its expected fresh 1920x1080 card (not blank/wrong/old VIDEO 9 black rack, not AI terminal screens); "
                    "text legible at half-size with no tofu/clipping/collisions; key numbers/spellings read correctly where legible; "
                    "no artifacts/stretching/old reused cards. Be concise, <=80 words. Do not invent defects."
                ),
            }
        )
    man = {
        "model": "qwen3-vl-8b-instruct",
        "max_tokens": 800,
        "items": items,
        "frames": frames,
    }
    out = QC / "qwen_frames_manifest_ep10.json"
    out.write_text(json.dumps(man, indent=2, ensure_ascii=False), encoding="utf-8")
    print("frames:")
    for f in frames:
        print(f"  {f['index']:2d} {f['t'] // 60:02d}:{f['t'] % 60:02d} -> {f['card']}")
    print("wrote", out)


if __name__ == "__main__":
    main()
