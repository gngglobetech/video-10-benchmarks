#!/usr/bin/env python3
"""FRESH Whisper round-trip check for VIDEO 10 (master/final transcript).

Normalizes transcript and asserts every load-bearing numeric/term token from the fresh measurements
survives ASR. Prints missing expectations; exits non-zero if any missing. Records known cosmetic ASR
homophones (DeepSeq for DeepSeek — audio verified in short/chunk samples; DSPARK spelling).
Usage: python check_whisper_roundtrip_ep10.py [transcript.json] [--out diff.txt]
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIVE = HERE.parent / "live"

EXPECTED = [
    # rig + model/engine timeline
    "176",
    "503",
    "1.2.19",
    "1.2.21",
    "1.2.22",
    "1.2.35",
    "1214",
    # prompt reading
    "660.9",
    "660.8",
    "661.2",
    "1,085",
    "1,084.7",
    "1,086.9",
    "1,754",
    "1,672",
    # decode structured / ordinary
    "74.6",
    "57.3",
    "85.75%",
    "1,059",
    "1,235",
    "40.1",
    "39.1",
    "41.2",
    "47.6",
    "44.8",
    "53.3",
    "45.5",
    "77.3%",
    # real traffic decode
    "50.8",
    "39.0",
    "71.5",
    "557",
    "600",
    "99.5",
    "871",
    "72.24%",
    "72.0%",
    "2,043",
    "2,304",
    "513",
    "737",
    "69.6%",
    # cache
    "1,655",
    "450.6",
    "423.3",
    "93.93%",
    "27.4",
    "2.1",
    "272,000",
    "1,280",
    "676,063",
    "675,715",
    "348",
    "3.6",
    "97",
    "2,577",
    "38.9",
    "66.2",
    "99.95%",
    "65,534",
    "37.8",
    "262,142",
    "37.9",
    "157",
    # daily workload / engine summaries
    "5.74",
    "137.9",
    "143",
    "96.8%",
    "211",
    "40.4%",
    "438",
    "95.5%",
    "789",
    "99.2%",
    "73",
    "92.2%",
    "243.5",
    "98.93%",
    "1.06",
    "49.6",
    "52.3",
    "44.4",
    "657",
    "100,000",
    "166",
    "512,000",
    # limits / concurrency
    "269",
    "272",
    "253",
    "220",
    "1546",
    "155029",
    "25.6",
    "25.4",
    "41.4",
    "10.3",
    "71.4",
    "6.5",
    "35.6",
    "168",
    "176",
    "461",
    "1,048,576",
    "2,500",
    # gap
    "384,000",
    "1.27",
    "4.11",
    "6.65",
    "13.29",
    "667",
    "300",
    "6.20",
    "13.79",
    "346",
    "7.16",
]

TERMS = [
    "deepseek",
    "tesla",
    "maya",
    "dspark",
    "live api",
    "engine bench",
    "concurrency",
    "cache",
]


def norm(text: str) -> str:
    t = text.lower()
    t = t.replace(",", "")
    t = t.replace("percent", "%")
    t = t.replace("d-spark", "dspark")
    t = t.replace(" d spark", " dspark")
    t = t.replace("’", "'")
    t = re.sub(r"\s+", " ", t)
    return t


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    transcript = Path(args[0]) if args else LIVE / "render-transcript-ep10.json"
    out = LIVE / "whisper-diff-ep10.txt"
    if "--out" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--out") + 1])
        if out in args:
            args.remove(str(out))
    if not transcript.exists():
        print("MISSING transcript:", transcript)
        raise SystemExit(2)
    data = json.loads(transcript.read_text(encoding="utf-8"))
    segs = data.get("segments", [])
    text = norm(" ".join(s["text"] for s in segs))
    missing = []
    for exp in EXPECTED + TERMS:
        e = norm(exp)
        if e not in text:
            missing.append(exp)
    homophones = []
    if "deepseq" in text:
        homophones.append(
            "DeepSeq (ASR homophone for DeepSeek; audio verified in samples/chunks)"
        )
    if "dspark" not in text and "d spark" in text:
        homophones.append("D-Spark spelling vs DSPARK")
    lines = [
        f"transcript: {transcript.name}; segments={len(segs)}; seconds={data.get('duration')}; span {segs[0]['start']:.2f}s .. {segs[-1]['end']:.2f}s"
        if segs
        else "no segments",
        f"expected tokens: {len(EXPECTED) + len(TERMS)}; missing: {len(missing)}",
        "missing: " + (", ".join(missing) if missing else "(none)"),
        "",
        "cosmetic ASR homophones observed (documented; audio verified separately):",
    ]
    lines += ["  " + h for h in homophones] or ["  (none)"]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))
    raise SystemExit(1 if missing else 0)


if __name__ == "__main__":
    main()
