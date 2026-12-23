#!/usr/bin/env python3
"""VIDEO 10 — FRESH live API performance probes on the live .69 Maya server (2026-12-22).

These are LIVE API PROBES, NOT a controlled engine bench (no server stop, no maya.py --bench).
Greedy temperature 0, thinking off, fixed prompts, server timings block captured verbatim.

Stages (incremental; writes live/api-probes-2026-12-22.json after every stage):
  core  : PP at ~2K/~8K (3 cold prompts each, distinct openings so no prefix reuse), structured
          decode topics (2 rounds x 3 official bench topics, 256 tokens), ordinary-text decode
          (3 short prose prompts + ordinary summary answers from PP runs), draft acceptance.
  burst : 3 simultaneous 256-token calls on live 3 slots, then 4 simultaneous calls to observe
          queueing + wall-vs-internal wait.
  depth : fresh ~64K and ~256K prompts (cold read) + immediate same-prompt repeat (cache hit).

No restart, no config change, no second server. Does not store prompt bodies (specs + sha256 only);
answers stored as short head/tail text. Labels every number as live API probe, not engine bench.
"""

from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import json
import statistics
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
LIVE.mkdir(parents=True, exist_ok=True)

BASE = "http://LAN-TOOL-HOST:8090"
CHAT = BASE + "/v1/chat/completions"
OUT_PATH = LIVE / "api-probes-2026-12-22.json"
STAMP = "2026-12-22"
OVERHEAD_TOKENS = 4  # tiny user prompt: content tokens 5 -> timings.prompt_n 9

ARTICLE_PARAS = [
    "At dawn the harbor office opens its shutters one by one, and the clerk logs the tide, the wind, and every arrival along the eastern pier. Three fishing boats come in before six, their decks wet with salt and their nets heavy with kelp, while a ferry waits beyond the breakwater for the signal lamp to turn green.",
    "The warehouse keeps a paper ledger for each crate that crosses its floor. Receivers write the weight, the grower, and the lot number in blue ink; auditors compare those entries against the shipping manifest every Friday. A single misplaced digit can hold a pallet for a week while two clerks walk the aisles with flashlights.",
    "Along the southern quay, a small workshop repairs marine radios and depth sounders. The technician tests each unit on a bench beside the window, solders a loose ground wire, then seals the casing with a fresh gasket. Most repairs take an afternoon, though corroded circuit boards sometimes stay on the shelf for a month.",
    "The town library keeps an archive of harbor maps stretching back to the nineteenth century. Volunteers photograph each chart, record its scale and annotation, and wrap the originals in acid-free folders. Students visit on Thursdays to trace how the shoreline moved after three major storms and where the old lighthouse once stood.",
    "Morning fog delays the market opening whenever visibility drops below one kilometer. Vendors cover their tables with canvas, and the harbor master posts a notice beside the north gate. By nine the fog usually lifts, the produce trucks arrive from the valley, and the smell of wet cardboard gives way to coffee and ripe figs.",
    "A weather station on the roof collects readings every ten minutes: temperature, humidity, barometric pressure, and rainfall. Its records feed a public dashboard that ferry captains check before departure. When a sensor fails, a technician climbs the ladder to clean the collector and replace the cable before the next scheduled reading.",
    "The ferry schedule changes with the season. In summer it runs four times daily; in winter it drops to two trips, one at midday and one after sunset. Tickets are printed at the kiosk near the ticket hall, and passengers with bicycles board first so the deck stays balanced while the vessel loads.",
    "Each evening the harbormaster walks the piers and notes which lamps need replacement. A broken lamp is marked with a red tag, and the maintenance crew collects the tags at seven the next morning. The route ends at the western beacon, where the keeper signs a paper slip confirming that the light still turns.",
]

STRUCTURED_TOPICS = [
    "Write a Python function that parses a CSV file into a list of dictionaries, with type hints and a docstring.",
    "Explain how photosynthesis works, step by step, for a high-school student.",
    "Write a complete HTML page with a canvas that draws a bouncing ball animation in JavaScript.",
]

ORDINARY_PROMPTS = [
    "Write about 220 words of plain English narrative prose describing a rainy morning at a small harbor town. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
    "Write about 220 words of plain English narrative prose describing a busy market queue just before closing time. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
    "Write about 220 words of plain English narrative prose describing a community garden on a warm afternoon. Use ordinary sentences and paragraphs only; no lists, no code, no headings, no dialogue.",
]

BURST_PROMPTS = [
    "Write a short Python function that reverses the words in a sentence while preserving punctuation, with type hints and a docstring.",
    "Explain how a bicycle gear shifter changes mechanical advantage, step by step, for a middle-school student.",
    "Write a minimal HTML page whose canvas draws a spinning square in JavaScript.",
    "Write a short Python function that groups words by their first letter, with type hints and a docstring.",
]

SUMMARY_QUESTION = (
    "In two plain-English paragraphs, summarize the article above. Do not use bullet points, "
    "headings, or code. Mention at least three concrete details from the text."
)


def http_json(url: str, payload: dict | None = None, timeout: int = 900) -> dict:
    if payload is None:
        req = urllib.request.Request(url)
    else:
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def tokenize_count(text: str, timeout: int = 240) -> int:
    return int(
        http_json(BASE + "/tokenize", {"content": text}, timeout=timeout)["count"]
    )


def tokenize_ids(text: str, timeout: int = 300) -> list[int]:
    return list(
        http_json(BASE + "/tokenize", {"content": text}, timeout=timeout)["tokens"]
    )


def detokenize(ids: list[int], timeout: int = 300) -> str:
    return http_json(BASE + "/detokenize", {"tokens": ids}, timeout=timeout)["content"]


def build_article_text(repeat: int) -> str:
    return "\n\n".join(ARTICLE_PARAS[i % len(ARTICLE_PARAS)] for i in range(repeat))


def make_cold_prompt(
    target_prompt_tokens: int,
    question: str,
    repeats: int,
    opening: str = "",
    tolerance: int = 12,
) -> tuple[str, dict]:
    """Build opening + truncated article + question near the requested prompt-token size.

    Each PP repeat uses a unique opening sentence at the very start, so the prefix differs and
    the server cannot reuse cached prefix tokens across repeats (cold prompt reads). Token count
    is calibrated with /tokenize + /detokenize; final prompt_n comes from response timings.
    """
    target_content = target_prompt_tokens - OVERHEAD_TOKENS
    open_tokens = tokenize_count(opening) if opening else 0
    q_tokens = tokenize_count(question)
    article_text = build_article_text(repeats)
    ids = tokenize_ids(article_text, timeout=300)
    need_article = target_content - open_tokens - q_tokens - 2
    if need_article < 1 or len(ids) < need_article:
        raise RuntimeError(f"article too short/need={need_article} ids={len(ids)}")
    content = ""
    actual = None
    for _ in range(6):
        body = detokenize(ids[:need_article], timeout=300)
        content = (opening + "\n\n" if opening else "") + body + "\n\n" + question
        actual = tokenize_count(content, timeout=300)
        delta = target_content - actual
        if abs(delta) <= tolerance:
            break
        need_article += delta
        if need_article < 1:
            raise RuntimeError("need_article fell below 1 during calibration")
    return content, {
        "requested_prompt_tokens": target_prompt_tokens,
        "tokenize_content_count": actual,
        "expected_prompt_n": actual + OVERHEAD_TOKENS,
        "opening_tokens": open_tokens,
        "question_tokens": q_tokens,
        "article_tokens_used": need_article,
        "chars": len(content),
        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(),
    }


def chat(prompt: str, max_tokens: int = 256) -> dict:
    body = {
        "model": "dsv4-1214",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0,
        "max_tokens": max_tokens,
        "reasoning_effort": "none",
        "chat_template_kwargs": {"enable_thinking": False},
        "stream": False,
    }
    req = urllib.request.Request(
        CHAT,
        data=json.dumps(body).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=900) as resp:
            out = json.loads(resp.read().decode("utf-8"))
        elapsed = time.time() - t0
        t = out.get("timings", {}) or {}
        u = out.get("usage", {}) or {}
        choice = (out.get("choices") or [{}])[0]
        text = choice.get("message", {}).get("content", "") or ""
        return {
            "ok": True,
            "wall_s": round(elapsed, 2),
            "prompt_n": u.get("prompt_tokens", t.get("prompt_n")),
            "completion_n": u.get("completion_tokens", t.get("predicted_n")),
            "cached_tokens_usage": (u.get("prompt_tokens_details") or {}).get(
                "cached_tokens"
            ),
            "prompt_ms": t.get("prompt_ms"),
            "prompt_per_second": t.get("prompt_per_second"),
            "prompt_per_token_ms": t.get("prompt_per_token_ms"),
            "predicted_ms": t.get("predicted_ms"),
            "predicted_per_second": t.get("predicted_per_second"),
            "predicted_per_token_ms": t.get("predicted_per_token_ms"),
            "cache_n": t.get("cache_n"),
            "draft_n": t.get("draft_n"),
            "draft_n_accepted": t.get("draft_n_accepted"),
            "finish_reason": choice.get("finish_reason"),
            "content_head": text[:90].replace("\n", " "),
            "content_tail": text[-60:].replace("\n", " "),
            "content_len": len(text),
        }
    except Exception as e:  # noqa: BLE001
        return {
            "ok": False,
            "wall_s": round(time.time() - t0, 2),
            "error": repr(e)[:500],
        }


def pct(arr: list[float], p: float) -> float | None:
    if not arr:
        return None
    a = sorted(arr)
    return a[int(p * (len(a) - 1))]


def summarize_rows(rows: list[dict], key: str) -> dict:
    ok = [r for r in rows if r.get("ok") and r.get(key) is not None]
    vals = [float(r[key]) for r in ok]
    dk = sum(r.get("draft_n_accepted") or 0 for r in ok)
    dd = sum(r.get("draft_n") or 0 for r in ok)
    return {
        "n": len(rows),
        "ok": len(ok),
        "median": round(statistics.median(vals), 2) if vals else None,
        "min": round(min(vals), 2) if vals else None,
        "max": round(max(vals), 2) if vals else None,
        "p10": round(pct(vals, 0.10), 2) if vals else None,
        "p90": round(pct(vals, 0.90), 2) if vals else None,
        "draft_accepted": dk,
        "draft_drawn": dd,
        "draft_pct": round(100.0 * dk / dd, 2) if dd else None,
        "prompt_n_values": sorted(
            {r.get("prompt_n") for r in ok if r.get("prompt_n") is not None}
        ),
        "completion_n_values": sorted(
            {r.get("completion_n") for r in ok if r.get("completion_n") is not None}
        ),
    }


def load_or_init(out_path: Path) -> dict:
    if out_path.exists():
        return json.loads(out_path.read_text(encoding="utf-8"))
    return {
        "label": "LIVE API PROBES on live .69 Maya v1.2.35 — NOT a controlled engine bench; no server stop/restart",
        "stamp": STAMP,
        "server": {
            "url": BASE,
            "model": "dsv4-1214",
            "params": {
                "temperature": 0,
                "max_tokens": 256,
                "reasoning_effort": "none",
                "chat_template_kwargs": {"enable_thinking": False},
                "stream": False,
            },
        },
        "stages": {},
    }


def save(out: dict) -> None:
    out["saved_at_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    OUT_PATH.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print("saved", OUT_PATH)


def run_core(out: dict) -> None:
    out["health_before_core"] = http_json(BASE + "/health")
    props = http_json(BASE + "/props")
    out["props_before_core"] = {
        "total_slots": props.get("total_slots"),
        "model_alias": props.get("model_alias"),
        "n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
    }
    stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}

    # ---- PP 2K / 8K: 3 cold prompts each ----
    pp = {}
    for label, target, repeats in (("PP_2K", 2048, 34), ("PP_8K", 8192, 132)):
        rows = []
        for i in range(1, 4):
            opening = (
                f"Cold reading {label} trial {i}. This opening line is unique to trial {i} so no prefix "
                f"was reused from another trial or from an earlier run."
            )
            content, spec = make_cold_prompt(target, SUMMARY_QUESTION, repeats, opening)
            r = chat(content, 256)
            r.update({"label": label, "trial": i, "spec": spec})
            rows.append(r)
            print(
                f"{label} trial{i}: prompt_n={r.get('prompt_n')} PP={r.get('prompt_per_second')} "
                f"TG={r.get('predicted_per_second')} draft={r.get('draft_n_accepted')}/{r.get('draft_n')} "
                f"wall={r.get('wall_s')}s cached={r.get('cached_tokens_usage')}",
                flush=True,
            )
        pp[label] = rows
    stage["PP_runs"] = pp
    stage["PP_summary"] = {
        label: {
            "prompt_pct_median_from_rows": summarize_rows(rows, "prompt_per_second"),
            "decode_tg": summarize_rows(rows, "predicted_per_second"),
        }
        for label, rows in pp.items()
    }

    # ---- structured decode: 2 rounds x 3 official bench topics ----
    struct_rows = []
    for rnd in range(1, 3):
        for i, topic in enumerate(STRUCTURED_TOPICS, start=1):
            r = chat(topic, 256)
            r.update({"round": rnd, "topic": i, "prompt_head": topic[:60]})
            struct_rows.append(r)
            print(
                f"structured r{rnd} t{i}: TG={r.get('predicted_per_second')} "
                f"draft={r.get('draft_n_accepted')}/{r.get('draft_n')} "
                f"completion={r.get('completion_n')} finish={r.get('finish_reason')}",
                flush=True,
            )
    stage["structured_decode"] = struct_rows
    stage["structured_summary"] = summarize_rows(struct_rows, "predicted_per_second")

    # ---- ordinary narrative decode: 3 short prose prompts ----
    ordinary_rows = []
    for i, prompt in enumerate(ORDINARY_PROMPTS, start=1):
        r = chat(prompt, 256)
        r.update({"ordinary_id": i, "prompt_head": prompt[:60]})
        ordinary_rows.append(r)
        print(
            f"ordinary narrative {i}: TG={r.get('predicted_per_second')} "
            f"draft={r.get('draft_n_accepted')}/{r.get('draft_n')} "
            f"completion={r.get('completion_n')} finish={r.get('finish_reason')}",
            flush=True,
        )
    # ordinary summary answers produced during PP runs
    ordinary_summary = []
    for label, rows in pp.items():
        for r in rows:
            rr = dict(r)
            rr["ordinary_id"] = f"summary_{label}_t{r.get('trial')}"
            ordinary_summary.append(rr)
    stage["ordinary_narrative"] = ordinary_rows
    stage["ordinary_summary_from_pp"] = ordinary_summary
    stage["ordinary_summary_short"] = summarize_rows(
        ordinary_rows, "predicted_per_second"
    )
    stage["ordinary_summary_long"] = summarize_rows(
        ordinary_summary, "predicted_per_second"
    )
    pooled = ordinary_rows + ordinary_summary
    stage["ordinary_pooled"] = summarize_rows(pooled, "predicted_per_second")

    stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["stages"]["core"] = stage
    save(out)


def run_burst(out: dict) -> None:
    stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}
    props = http_json(BASE + "/props")
    stage["total_slots_at_burst"] = props.get("total_slots")

    def one(idx: int, prompt: str, barrier_start: float) -> dict:
        start_offset = round(time.time() - barrier_start, 3)
        r = chat(prompt, 256)
        r.update(
            {"idx": idx, "start_offset_s": start_offset, "prompt_head": prompt[:70]}
        )
        if r.get("ok"):
            internal_s = (
                (r.get("prompt_ms") or 0) + (r.get("predicted_ms") or 0)
            ) / 1000.0
            r["internal_sum_s"] = round(internal_s, 2)
            r["wait_estimate_s"] = round(max(0.0, r["wall_s"] - internal_s), 2)
        return r

    for n in (3, 4):
        barrier = time.time() + 0.3
        with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
            futs = [ex.submit(one, i, BURST_PROMPTS[i], barrier) for i in range(n)]
            rows = [f.result() for f in futs]
        rows.sort(key=lambda r: r["idx"])
        stage[f"burst_{n}"] = rows
        ok = [r for r in rows if r.get("ok")]
        stage[f"burst_{n}_summary"] = {
            "n": n,
            "ok": len(ok),
            "wall_s_values": [r.get("wall_s") for r in rows],
            "start_offsets_s": [r.get("start_offset_s") for r in rows],
            "wait_estimate_s": [r.get("wait_estimate_s") for r in rows],
            "tg_median": round(
                statistics.median([r["predicted_per_second"] for r in ok]), 2
            )
            if ok
            else None,
            "tg_values": [r.get("predicted_per_second") for r in rows],
        }
        print(f"burst {n}: slots={stage['total_slots_at_burst']}", flush=True)
        for r in rows:
            print(
                f"  req{r['idx'] + 1}: start_off={r.get('start_offset_s')} wall={r.get('wall_s')} "
                f"internal={r.get('internal_sum_s')} wait_est={r.get('wait_estimate_s')} "
                f"TG={r.get('predicted_per_second')} completion={r.get('completion_n')} ok={r.get('ok')}",
                flush=True,
            )
        if n == 3:
            time.sleep(1.5)
    stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["stages"]["burst"] = stage
    save(out)


def run_depth(out: dict) -> None:
    stage = {"started_local": time.strftime("%Y-%m-%d %H:%M:%S")}
    depth = {}
    for label, target, repeats in (
        ("DEPTH_64K", 65536, 1060),
        ("DEPTH_256K", 262144, 4200),
    ):
        # Fresh unique opening for cold first read; repeat identical prompt immediately for cache reuse.
        opening = (
            f"Depth probe {label} 2026-12-22. This opening is unique to the {label} prompt so the first "
            f"read is cold and begins with a fresh prefix."
        )
        content, spec = make_cold_prompt(
            target, SUMMARY_QUESTION, repeats, opening, tolerance=12
        )
        print(
            f"{label}: built content tokenize={spec['tokenize_content_count']} expected prompt_n={spec['expected_prompt_n']} chars={spec['chars']}",
            flush=True,
        )
        first = chat(content, 256)
        print(
            f"{label} first: ok={first.get('ok')} prompt_n={first.get('prompt_n')} "
            f"PP={first.get('prompt_per_second')} prompt_ms={first.get('prompt_ms')} "
            f"TG={first.get('predicted_per_second')} cache_n={first.get('cache_n')} "
            f"usage_cached={first.get('cached_tokens_usage')} wall={first.get('wall_s')}",
            flush=True,
        )
        second = chat(content, 256)
        print(
            f"{label} repeat: ok={second.get('ok')} prompt_n={second.get('prompt_n')} "
            f"PP={second.get('prompt_per_second')} prompt_ms={second.get('prompt_ms')} "
            f"TG={second.get('predicted_per_second')} cache_n={second.get('cache_n')} "
            f"usage_cached={second.get('cached_tokens_usage')} wall={second.get('wall_s')}",
            flush=True,
        )
        depth[label] = {"spec": spec, "first_cold": first, "repeat_cached": second}
        time.sleep(1.0)
    stage["depth"] = depth
    stage["finished_local"] = time.strftime("%Y-%m-%d %H:%M:%S")
    out["stages"]["depth"] = stage
    save(out)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument(
        "stages", nargs="*", default=["core"], choices=["core", "burst", "depth"]
    )
    args = ap.parse_args()
    out = load_or_init(OUT_PATH)
    print("server:", BASE, "model dsv4-1214", "stages:", args.stages)
    for st in args.stages:
        print("=== STAGE", st, "===", flush=True)
        if st == "core":
            run_core(out)
        elif st == "burst":
            run_burst(out)
        elif st == "depth":
            run_depth(out)
    print("DONE")


if __name__ == "__main__":
    main()
