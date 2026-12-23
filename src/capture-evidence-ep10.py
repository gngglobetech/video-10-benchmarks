#!/usr/bin/env python3
"""VIDEO 10 fresh read-only capture from LAN-TOOL-HOST (2026-12-22).

Builds a brand-new snapshot for the performance episode: health/models/props,
git/version/backup timeline, live config+cmdline, token-savings bands+daily rows,
server-log decode/expert-cache/cold-start/queue aggregates, engine request-summary
aggregates per model-load segment (decode, prompt reuse, DSpark acceptance, max
prompt, sample real request), GPU/RAM state, and raw log lines for typeset cards.

Safety: GET/log reads only. No restart, no config change, no savings reset.
No /status tail or prompt content is stored (the live /status endpoint embeds
session text); only sanitized numeric fields are captured.
"""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
LIVE.mkdir(parents=True, exist_ok=True)

HOST = "owner@LAN-TOOL-HOST"
STAMP = "2026-12-22"

REMOTE = r"""
import datetime, json, os, re, statistics, subprocess, time, urllib.request

out = {}
out["captured_at_host"] = subprocess.check_output(["date", "+%F %T %Z"]).decode().strip()
out["captured_at_epoch"] = time.time()

def get_json(url):
    with urllib.request.urlopen(url, timeout=8) as r:
        return json.loads(r.read().decode())

out["health"] = get_json("http://127.0.0.1:8090/health")
models = get_json("http://127.0.0.1:8090/v1/models")
out["models"] = models
props = get_json("http://127.0.0.1:8090/props")
# sanitized props only (chat_template is huge; no prompt content)
out["props_sanitized"] = {
    "total_slots": props.get("total_slots"),
    "model_alias": props.get("model_alias"),
    "n_ctx": props.get("default_generation_settings", {}).get("n_ctx"),
    "params": props.get("default_generation_settings", {}).get("params"),
}
try:
    st = get_json("http://127.0.0.1:8090/status")
    out["status_sanitized"] = {
        "busy": st.get("busy"), "queued": st.get("queued"),
        "engine": {k: st.get("engine", {}).get(k) for k in (
            "model", "model_label", "max_context", "context", "kv", "kv_resident",
            "expert_slots", "cpu_experts", "ram_experts", "cpu_threads", "maya_version",
            "dspark", "speculation")},
        "live": {k: st.get("live", {}).get(k) for k in (
            "state", "queued", "active", "writing", "spec_off", "phase")},
    }
except Exception as e:
    out["status_error"] = repr(e)

root = "/home/owner/project-maya"
out["version_file"] = open(root + "/VERSION").read().strip()
out["git_describe"] = subprocess.check_output(["git", "describe", "--tags"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
out["git_rev"] = subprocess.check_output(["git", "rev-parse", "--short", "HEAD"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
out["git_subject"] = subprocess.check_output(["git", "log", "-1", "--format=%ci %s"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()

tags = {}
for t in ["v1.2.19", "v1.2.21", "v1.2.22", "v1.2.35"]:
    try:
        tag_obj = subprocess.check_output(["git", "rev-parse", t], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
        commit = subprocess.check_output(["git", "rev-parse", t + "^{commit}"], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
        date = subprocess.check_output(["git", "log", "-1", "--format=%cs", commit], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
        subj = subprocess.check_output(["git", "log", "-1", "--format=%s", commit], cwd=root, stderr=subprocess.DEVNULL).decode().strip()
        tags[t] = {"tag_object": tag_obj[:8], "commit": commit[:8], "commit_full": commit, "commit_date": date, "subject": subj}
    except Exception as e:
        tags[t] = {"error": repr(e)}
out["tags"] = tags

backups = []
bdir = root + "/backups"
if os.path.isdir(bdir):
    for name in sorted(os.listdir(bdir)):
        if name.startswith("pre-v1.2."):
            p = os.path.join(bdir, name)
            n = 0; sz = 0
            for dp, _, fs in os.walk(p):
                for f in fs:
                    try:
                        stt = os.stat(os.path.join(dp, f)); n += 1; sz += stt.st_size
                    except OSError:
                        pass
            backups.append({"name": name, "files": n, "bytes": sz})
out["backups"] = backups
out["backup_pointers"] = sorted(f for f in os.listdir(root) if f.startswith(".last-backup"))

cfg_text = open(root + "/maya-dsv4-1214.json").read()
out["config_text"] = cfg_text
try:
    out["config"] = json.loads(cfg_text)
except Exception as e:
    out["config_error"] = repr(e)
out["config_stat"] = subprocess.check_output(["stat", "-c", "%y %s", root + "/maya-dsv4-1214.json"]).decode().strip()

ps = subprocess.check_output(["ps", "-eo", "pid,ppid,etime,cmd"], text=True).splitlines()
out["processes"] = [l.strip() for l in ps if ("maya.py" in l or "maya-ds4" in l or "serve/server.py" in l) and "grep" not in l]

try:
    ns = subprocess.check_output(["nvidia-smi", "--query-gpu=index,name,memory.used,memory.total,power.draw,utilization.gpu,temperature.gpu",
                                  "--format=csv,noheader"], text=True).strip().splitlines()
    out["nvidia_smi_rows"] = ns
    out["nvidia_smi_raw"] = "\n".join(ns)
    out["nvidia_smi_text"] = subprocess.check_output(["nvidia-smi"], text=True)
except Exception as e:
    out["nvidia_smi_error"] = repr(e)

try:
    out["nvidia_smi_compute_apps"] = subprocess.check_output(
        ["nvidia-smi", "--query-compute-apps=pid,process_name,used_memory", "--format=csv,noheader"], text=True).strip().splitlines()
except Exception as e:
    out["nvidia_smi_compute_apps_error"] = repr(e)

out["free_h"] = subprocess.check_output(["free", "-h"], text=True).strip()
out["swap_show"] = subprocess.check_output(["swapon", "--show"], text=True).strip()
out["disk_root"] = subprocess.check_output(["df", "-h", "/"], text=True).splitlines()[-1].strip()
out["cpu_summary"] = "\n".join(l.strip() for l in subprocess.check_output(["lscpu"], text=True).splitlines()
                               if any(k in l for k in ["Model name:", "Socket(s)", "Thread(s) per core", "Core(s) per socket:", "NUMA nodes"]))

# ---- token-savings (read-only) ----
ts = json.load(open(root + "/token-savings.json"))
cfg_key = "maya-dsv4-1214.json"
m = ts["models"].get(cfg_key, {})
daily = {}
for d in sorted(ts.get("usage", {}).get("days", {}).keys()):
    rows = {k: v for k, v in ts["usage"]["days"][d].items() if "dsv4-1214" in k}
    if rows:
        daily[d] = rows
out["token_savings"] = {
    "cfg_key": cfg_key, "model": m.get("model"), "quant": m.get("quant"),
    "since_epoch": m.get("since"), "bands": m.get("bands"), "daily_rows": daily,
    "daily_row_count": len(daily), "prices": ts.get("prices"),
}

# ---- server log aggregates ----
slog = "/home/owner/dsv4-1214-server.log"
lines = open(slog, errors="replace").read().splitlines()
done_re = re.compile(r" done: ([0-9,]+) tokens in ([0-9,.]+) s \(([0-9.]+) tok/s\) \(([^)]*)\), expert cache ([0-9.]+)% hit")
vals, toks, secs, hits, reasons = [], [], [], [], {}
done_lines = 0; unmatched = []
for l in lines:
    if " done: " in l and "tok/s" in l:
        done_lines += 1
        mm = done_re.search(l)
        if not mm:
            unmatched.append(l[:200]); continue
        t = int(mm.group(1).replace(",", "")); s = float(mm.group(2).replace(",", ""))
        vals.append(float(mm.group(3))); hits.append(float(mm.group(5)))
        toks.append(t); secs.append(s)
        reason = mm.group(4)
        reasons[reason] = reasons.get(reason, 0) + 1

def pct(arr, p):
    a = sorted(arr)
    if not a: return None
    return a[int(p * (len(a) - 1))]

starts = [int(x.group(1)) for l in lines for x in [re.search(r"still starting \((\d+) s\)", l)] if x]
waits = [int(x.group(1)) for l in lines for x in [re.search(r"waited (\d+) s for the engine", l)] if x]
warns = [int(x.group(1)) for l in lines for x in [re.search(r"waited for the engine for up to (\d+) s", l)] if x]
warn_places = [int(x.group(1)) for l in lines for x in [re.search(r"(\d+) of (\d+) place\(s\) in use", l)] if x]
ready_idx = [i for i, l in enumerate(lines) if "ready:" in l]
parallel_lines = [l.strip() for l in lines if "conversations at once" in l]
ready_lines = [lines[i][:200] for i in ready_idx]

# current server run = lines after last ready line
cur = lines[ready_idx[-1] + 1:] if ready_idx else []
cur_rows = []
for l in cur:
    mm = done_re.search(l) if (" done: " in l and "tok/s" in l) else None
    if mm:
        cur_rows.append((float(mm.group(3)), int(mm.group(1).replace(",", "")), float(mm.group(2).replace(",", "")), float(mm.group(5)), mm.group(4)))
cur_vals = [r[0] for r in cur_rows]

out["server_log"] = {
    "path": slog, "line_count": len(lines), "done_lines": done_lines, "parsed": len(vals),
    "unmatched_samples": unmatched[:5],
    "tokens_total": sum(toks), "decode_tok_s_median": round(statistics.median(vals), 2) if vals else None,
    "decode_p10": round(pct(vals, 0.10), 2) if vals else None,
    "decode_p90": round(pct(vals, 0.90), 2) if vals else None,
    "decode_min": min(vals) if vals else None, "decode_max": max(vals) if vals else None,
    "token_weighted_tok_s": round(sum(toks) / sum(secs), 2) if toks and sum(secs) else None,
    "median_answer_tokens": statistics.median(toks) if toks else None,
    "median_answer_seconds": statistics.median(secs) if secs else None,
    "cache_median_pct": statistics.median(hits) if hits else None,
    "cache_min_pct": min(hits) if hits else None, "cache_max_pct": max(hits) if hits else None,
    "reasons": reasons,
    "ready_count": len(ready_idx), "ready_lines": ready_lines,
    "parallel_lines": parallel_lines,
    "still_starting_max_s": max(starts) if starts else None,
    "still_starting_count": len(starts),
    "engine_wait_max_s": max(waits) if waits else None,
    "engine_wait_count": len(waits),
    "engine_waits_list": waits[-20:],
    "warning_wait_max_s": max(warns) if warns else None,
    "warning_wait_count": len(warns),
    "warning_place_values": sorted(set(warn_places)),
    "cancel_lines": [l[:200] for l in lines if "cancel=True" in l or "disconnect" in l.lower()][:5],
    "current_run_done_count": len(cur_rows),
    "current_run_decode_median": round(statistics.median(cur_vals), 2) if cur_vals else None,
    "current_run_decode_p10": round(pct(cur_vals, 0.10), 2) if cur_vals else None,
    "current_run_decode_p90": round(pct(cur_vals, 0.90), 2) if cur_vals else None,
    "current_run_tokens": sum(r[1] for r in cur_rows) if cur_rows else None,
    "raw_done_samples": [l[:240] for l in lines if " done: " in l and "tok/s" in l][:4],
    "raw_done_latest": [l[:240] for l in lines if " done: " in l and "tok/s" in l][-4:],
    "raw_startup_samples": [lines[i][:200] for i in range(ready_idx[-1] - 11, ready_idx[-1] + 1)] if ready_idx else [],
}

# ---- engine log request summaries ----
elog = root + "/maya-dsv4-1214.log"
elines = open(elog, errors="replace").read().splitlines()
load_starts = [i for i, l in enumerate(elines) if "loading the model" in l]
req_re = re.compile(
    r"maya ds4 serve: request (\d+): prompt (\d+) tokens = (\d+) reused \+ (\d+) read in (\d+) ms \(([0-9.]+) tok/s\), "
    r"(\d+) generated in (\d+) ms \(([0-9.]+) tok/s(?:, (\d+) conversations running)?; drafts (\d+) of (\d+) kept"
    r"(?:, DSpark (\d+) of (\d+))?\)"
)
segments = []
for j, s in enumerate(load_starts):
    e = load_starts[j + 1] if j + 1 < len(load_starts) else len(elines)
    rows = []; unmatched_req = []
    for idx, l in enumerate(elines[s:e], start=s):
        if "maya ds4 serve: request " in l:
            mm = req_re.search(l)
            if mm:
                rows.append({
                    "req": int(mm.group(1)), "prompt": int(mm.group(2)), "reused": int(mm.group(3)),
                    "read": int(mm.group(4)), "read_ms": int(mm.group(5)), "pp": float(mm.group(6)),
                    "gen": int(mm.group(7)), "gen_ms": int(mm.group(8)), "tg": float(mm.group(9)),
                    "conversations": int(mm.group(10)) if mm.group(10) is not None else None,
                    "kept": int(mm.group(11)), "drawn": int(mm.group(12)),
                    "dspark_kept": int(mm.group(13)) if mm.group(13) is not None else None,
                    "dspark_drawn": int(mm.group(14)) if mm.group(14) is not None else None,
                    "line_no": idx + 1, "raw": l[:260],
                })
            else:
                unmatched_req.append(l[:220])
    seg = {"segment": j + 1, "lines_start": s + 1, "lines_end": e, "request_summaries": len(rows),
           "unmatched_request_samples": unmatched_req[:3]}
    if rows:
        tp = sum(r["prompt"] for r in rows); tr = sum(r["reused"] for r in rows)
        tg = [r["tg"] for r in rows]; pp_big = [r["pp"] for r in rows if r["read"] > 500]
        dk = sum(r["kept"] for r in rows); dd = sum(r["drawn"] for r in rows)
        ds_k = [r["dspark_kept"] for r in rows if r["dspark_kept"] is not None]
        ds_d = [r["dspark_drawn"] for r in rows if r["dspark_drawn"] is not None]
        maxrow = max(rows, key=lambda r: r["prompt"])
        big = [r for r in rows if r["prompt"] >= 100000]
        seg.update({
            "first_req_id": rows[0]["req"], "last_req_id": rows[-1]["req"],
            "prompt_total": tp, "reused_total": tr,
            "reuse_pct": round(100.0 * tr / tp, 2) if tp else None,
            "read_total": sum(r["read"] for r in rows),
            "generated_total": sum(r["gen"] for r in rows),
            "decode_median": round(statistics.median(tg), 2),
            "decode_p10": round(pct(tg, 0.10), 2), "decode_p90": round(pct(tg, 0.90), 2),
            "decode_min": round(min(tg), 2), "decode_max": round(max(tg), 2),
            "drafts_kept": dk, "drafts_drawn": dd,
            "draft_pct": round(100.0 * dk / dd, 2) if dd else None,
            "dspark_pairs": len(ds_k),
            "dspark_kept": sum(ds_k), "dspark_drawn": sum(ds_d),
            "dspark_pct": round(100.0 * sum(ds_k) / sum(ds_d), 2) if ds_d else None,
            "max_prompt": maxrow["prompt"], "max_prompt_req": maxrow["req"],
            "max_prompt_line": maxrow["raw"],
            "requests_ge_100k": len(big),
            "requests_ge_512k": sum(1 for r in rows if r["prompt"] >= 512000),
            "last_request": rows[-1]["raw"],
            "last_request_id": rows[-1]["req"], "last_prompt": rows[-1]["prompt"],
            "last_generated": rows[-1]["gen"], "last_tg": rows[-1]["tg"],
            "pp_median_read_gt500": round(statistics.median(pp_big), 1) if pp_big else None,
            "pp_p10_read_gt500": round(pct(pp_big, 0.10), 1) if pp_big else None,
            "pp_p90_read_gt500": round(pct(pp_big, 0.90), 1) if pp_big else None,
            "sample_recent_big": big[-3:][::-1] if big else [],
        })
    segments.append(seg)
out["engine_log"] = {"path": elog, "line_count": len(elines), "load_starts": len(load_starts),
                     "segments": segments, "raw_req_unmatched_total": sum(len(s["unmatched_request_samples"]) for s in segments)}

# engine startup/load time hints in engine log
out["engine_ready_banners"] = [l[:200] for l in elines if "ready" in l.lower() and ("ds4" in l.lower() or "http" in l.lower())][-5:]

print(json.dumps(out))
"""


def main() -> None:
    tmp = Path("C:/Users/owner/AppData/Local/Temp/opencode/ep10_capture_remote.py")
    tmp.parent.mkdir(parents=True, exist_ok=True)
    tmp.write_text(REMOTE, encoding="utf-8")
    cp = subprocess.run(
        ["scp", str(tmp), HOST + ":/tmp/ep10_capture.py"],
        capture_output=True,
        text=True,
        check=False,
    )
    if cp.returncode != 0:
        raise SystemExit("scp failed: " + cp.stderr[:500])
    probe = subprocess.run(
        ["ssh", HOST, "python3 /tmp/ep10_capture.py"],
        capture_output=True,
        text=True,
        check=False,
    )
    if probe.returncode != 0:
        raise SystemExit("remote probe failed: " + probe.stderr[:1200])
    snap = json.loads(probe.stdout)
    snap_path = LIVE / f"capture-{STAMP}.json"
    snap_path.write_text(json.dumps(snap, indent=2), encoding="utf-8")
    print(
        f"wrote {snap_path} ({snap_path.stat().st_size} B) capture_host_time={snap['captured_at_host']}"
    )

    # raw read-only copy of token-savings.json
    ts = subprocess.run(
        ["ssh", HOST, "cat /home/owner/project-maya/token-savings.json"],
        capture_output=True,
        check=False,
    )
    if ts.returncode != 0 or not ts.stdout:
        raise SystemExit("token-savings copy failed")
    ts_path = LIVE / f"token-savings-snapshot-{STAMP}.json"
    ts_path.write_bytes(ts.stdout)
    print(f"wrote {ts_path} ({ts_path.stat().st_size} B)")

    # quick summary print (fresh numbers only)
    b = snap["token_savings"]["bands"]["base"]
    prompt = b["input"] + b["cached"]
    print(
        "METER:",
        b["requests"],
        "req",
        f"{b['input']:,}",
        "miss",
        f"{b['cached']:,}",
        "cache",
        f"{prompt:,}",
        "prompt",
        f"{100 * b['cached'] / prompt:.2f}% cached",
        f"{b['output']:,}",
        "out",
    )
    print(
        "SLOTS:",
        snap["props_sanitized"]["total_slots"],
        "config args:",
        snap["config"]["args"],
    )
    print(
        "SERVER:",
        snap["server_log"]["parsed"],
        "parsed; median",
        snap["server_log"]["decode_tok_s_median"],
        "p10",
        snap["server_log"]["decode_p10"],
        "p90",
        snap["server_log"]["decode_p90"],
        "cache",
        snap["server_log"]["cache_median_pct"],
        "max_wait",
        snap["server_log"]["engine_wait_max_s"],
        "cold",
        snap["server_log"]["still_starting_max_s"],
    )
    for s in snap["engine_log"]["segments"]:
        if s["request_summaries"]:
            print(
                "SEG",
                s["segment"],
                "req",
                s["request_summaries"],
                "reuse",
                s["reuse_pct"],
                "%",
                "TG med",
                s["decode_median"],
                "drafts",
                s["draft_pct"],
                "% dspark",
                s.get("dspark_pct"),
                "% max prompt",
                s["max_prompt"],
                "req",
                s["max_prompt_req"],
            )
    print(
        "engine unmatched request lines:", snap["engine_log"]["raw_req_unmatched_total"]
    )


if __name__ == "__main__":
    main()
