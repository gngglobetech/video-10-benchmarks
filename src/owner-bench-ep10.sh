#!/usr/bin/env bash
# VIDEO 10 OWNER-ONLY gold-standard bench script for LAN-TOOL-HOST (Project Maya v1.2.35, dsv4-1214).
# NOT executed by the agent. Requires explicit CONFIRM_STOP_MAYA=YES; otherwise prints plan and exits 2.
# Stops the live server, runs upstream `maya.py --bench` for 3 config variants, relaunches live form,
# verifies health/slots. Writes results under /home/owner/bench-ep10-<timestamp>/.
set -euo pipefail

ROOT="/home/owner/project-maya"
HOST="LAN-TOOL-HOST"
PORT="8090"
CFG_NAME="maya-dsv4-1214.json"
CFG="$ROOT/$CFG_NAME"
PY="$ROOT/.venv/bin/python"
LOG="/home/owner/dsv4-1214-server.log"
STAMP="$(date -u +%Y%m%d-%H%M%S)"
OUT="/home/owner/bench-ep10-$STAMP"

plan() {
  cat <<EOF
VIDEO 10 owner bench plan (no changes made):
  host: $HOST  project: $ROOT  config: $CFG
  result dir (when run): $OUT
  steps:
    1. preflight health/props/cmdline/version
    2. anchored SIGTERM stop of dsv4-1214 live server; wait port $PORT closed
    3. variants: LIVE (config as-is), NO_PARALLEL (drop --parallel 3), DSPARK_OFF (--dspark off)
       run: $PY maya.py --bench --config <tempcfg> --bench-wait 0
    4. relaunch exact live form:
       cd $ROOT && setsid nohup $PY maya.py --yes --backend cuda --port $PORT --config $CFG >> $LOG 2>&1 < /dev/null &
    5. poll /health up to 300s; verify version 1.2.35, model dsv4-1214, /props total_slots 3
  expected downtime: ~15-25 min
  Re-run with: CONFIRM_STOP_MAYA=YES bash $0
EOF
}

if [ "${CONFIRM_STOP_MAYA:-}" != "YES" ]; then
  plan
  exit 2
fi

if [ ! -f "$CFG" ] || [ ! -x "$PY" ]; then
  echo "FAIL: missing $CFG or $PY" >&2
  exit 1
fi
mkdir -p "$OUT"
exec > >(tee -a "$OUT/run.log") 2>&1

echo "== VIDEO 10 owner bench start $(date '+%F %T %Z') =="
echo "host: $(hostname)  uptime: $(uptime)"

echo "-- preflight --"
curl -sS --max-time 8 "http://127.0.0.1:$PORT/health" | tee "$OUT/health-before.json"; echo
curl -sS --max-time 8 "http://127.0.0.1:$PORT/props" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps({"slots":d.get("total_slots"),"ctx":d.get("default_generation_settings",{}).get("n_ctx")}))' | tee "$OUT/props-before.json"; echo
ps -eo pid,ppid,etime,cmd | grep -E "maya.py|serve/server.py|maya-ds4" | grep -v grep | tee "$OUT/processes-before.txt" || true
sha256sum "$CFG" | tee "$OUT/config-sha-before.txt"
cp -a "$CFG" "$OUT/live-config-copy.json"
git -C "$ROOT" describe --tags | tee "$OUT/git-describe.txt"
git -C "$ROOT" rev-parse --short HEAD | tee "$OUT/git-head.txt"

echo "-- stop live server (anchored) --"
mapfile -t PIDS < <(pgrep -f "[s]erve/server.py --engine maya --config $ROOT/$CFG_NAME --port $PORT" || true)
if [ "${#PIDS[@]}" -eq 0 ]; then
  echo "WARN: no running live server matched; checking port"
else
  for p in "${PIDS[@]}"; do
    if [ "$(readlink /proc/$p/cwd 2>/dev/null || true)" = "$ROOT" ]; then
      echo "SIGTERM server.py pid=$p"
      kill -TERM "$p" || true
    fi
  done
fi
for i in $(seq 1 60); do
  if ! pgrep -f "[s]erve/server.py --engine maya --config $ROOT/$CFG_NAME --port $PORT" >/dev/null 2>&1; then break; fi
  sleep 2
done
# stop leftover launcher/engine tied to this config so GPU is free for bench
for pat in "[m]aya.py --yes --backend cuda --port $PORT --config $ROOT/$CFG_NAME" "[m]aya-ds4 --serve --pack /home/owner/Maya-data/models/DeepSeek-V4.1-Flash-1214-Maya-GGUF/Maya-S/maya-ds4"; do
  pgrep -f "$pat" | while read -r p; do
    [ "$(readlink /proc/$p/cwd 2>/dev/null || true)" = "$ROOT" ] && kill -TERM "$p" 2>/dev/null || true
  done
done
for i in $(seq 1 30); do
  if ! pgrep -f "[m]aya-ds4 --serve --pack" >/dev/null 2>&1; then break; fi
  sleep 2
done
if curl -sS --max-time 2 "http://127.0.0.1:$PORT/health" >/dev/null 2>&1; then
  echo "FAIL: port $PORT still serving after stop; aborting before bench" >&2
  exit 1
fi
echo "server stopped; port $PORT closed; GPU free for bench"

echo "-- build temp variant configs (live config untouched) --"
python3 - "$CFG" "$OUT" <<'PYCFG'
import json, sys
from pathlib import Path
cfg = json.loads(Path(sys.argv[1]).read_text())
out = Path(sys.argv[2])
args = list(cfg["args"])

def set_flag(args, flag, value):
    args = list(args)
    if flag in args:
        i = args.index(flag)
        if value is None:
            del args[i:i+2]
        else:
            args[i+1] = str(value)
    elif value is not None:
        args += [flag, str(value)]
    return args

variants = {}
variants["LIVE"] = json.loads(json.dumps(cfg))
c = json.loads(json.dumps(cfg)); c["args"] = set_flag(args, "--parallel", None); variants["NO_PARALLEL"] = c
c = json.loads(json.dumps(cfg)); c["args"] = set_flag(args, "--dspark", "off"); variants["DSPARK_OFF"] = c
for name, v in variants.items():
    v["log"] = str(out / f"{name}.engine.log")
    (out / f"bench-config-{name}.json").write_text(json.dumps(v, indent=1))
    print(name, v["args"])
PYCFG

echo "-- run official maya.py --bench variants --"
SUMMARY="$OUT/SUMMARY.txt"
: > "$SUMMARY"
for name in LIVE NO_PARALLEL DSPARK_OFF; do
  echo "=== VARIANT $name ($(date '+%F %T %Z')) ==="
  tmpcfg="$OUT/bench-config-$name.json"
  log="$OUT/$name.log"
  t0=$(date +%s)
  set +e
  ( cd "$ROOT" && "$PY" maya.py --bench --config "$tmpcfg" --bench-wait 0 ) >"$log" 2>&1
  rc=$?
  set -e
  t1=$(date +%s)
  elapsed=$((t1 - t0))
  echo "variant $name exit=$rc wall=${elapsed}s log=$log"
  if [ -f "$ROOT/maya-bench.txt" ]; then
    cp "$ROOT/maya-bench.txt" "$OUT/maya-bench-$name.txt"
    echo "--- maya-bench-$name.txt ---"
    cat "$OUT/maya-bench-$name.txt"
  else
    echo "WARN: $ROOT/maya-bench.txt missing for $name"
  fi
  echo "$name exit=$rc wall_s=$elapsed log=$log bench_txt=$OUT/maya-bench-$name.txt" >> "$SUMMARY"
done

echo "-- relaunch exact live form --"
cd "$ROOT"
setsid nohup "$PY" maya.py --yes --backend cuda --port "$PORT" --config "$CFG" >>"$LOG" 2>&1 </dev/null &
echo "launched; waiting for health (expected ~220 s)..."
ok=0
for i in $(seq 1 150); do
  h="$(curl -sS --max-time 3 "http://127.0.0.1:$PORT/health" 2>/dev/null || true)"
  if printf '%s' "$h" | grep -q '"status": "ok"'; then echo "$h" > "$OUT/health-after.json"; ok=1; break; fi
  sleep 2
done
if [ "$ok" -ne 1 ]; then
  echo "FAIL: server did not become healthy within 300s. Retry relaunch command:" | tee -a "$SUMMARY"
  echo "cd $ROOT && setsid nohup $PY maya.py --yes --backend cuda --port $PORT --config $CFG >> $LOG 2>&1 < /dev/null &" | tee -a "$SUMMARY"
  echo "rollback check: sh $ROOT/tools/rollback-v1.2.35.sh check" | tee -a "$SUMMARY"
  exit 1
fi
echo "health-after: $(cat "$OUT/health-after.json")"
curl -sS --max-time 8 "http://127.0.0.1:$PORT/props" | python3 -c 'import sys,json; d=json.load(sys.stdin); print(json.dumps({"slots":d.get("total_slots"),"ctx":d.get("default_generation_settings",{}).get("n_ctx")}))' | tee "$OUT/props-after.json"; echo
curl -sS --max-time 8 "http://127.0.0.1:$PORT/v1/models" > "$OUT/models-after.json"; cat "$OUT/models-after.json"; echo

echo "-- verify --"
python3 - "$OUT" <<'PYVERIFY'
import json, sys
from pathlib import Path
out = Path(sys.argv[1])
health = json.loads((out / "health-after.json").read_text())
props = json.loads((out / "props-after.json").read_text())
checks = {
    "health_status_ok": health.get("status") == "ok",
    "version_1_2_35": health.get("version") == "1.2.35",
    "model_dsv4_1214": health.get("model") == "dsv4-1214",
    "ctx_1048576": health.get("max_context") == 1048576,
    "slots_3": props.get("slots") == 3,
}
print(checks)
(out / "verify.json").write_text(json.dumps(checks, indent=2))
if not all(checks.values()):
    print("FAIL verify"); sys.exit(1)
print("VERIFY PASS")
PYVERIFY

echo "== DONE $(date '+%F %T %Z') results: $OUT =="
echo "SUMMARY:"
cat "$SUMMARY"
echo "Copy back: scp -r owner@$HOST:$OUT <windows package>/live/owner-bench/"
