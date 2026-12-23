#!/usr/bin/env python3
"""Build VIDEO 10 draft v1 SRT from the final render Whisper transcript (fresh, 100% coverage).

- Input: live/render-transcript-ep10.json (Whisper verbose_json segments), default video path.
- Cues are made contiguous from 0.0 to the video duration (each cue ends at the next cue start, last
  ends at total duration) so SRT coverage is 100%; text wrapped to <=2 lines (~42 chars per line).
- Writes 05-exports/video-10-draft-v1.srt + qc/srt-audit-ep10.json; exits nonzero on gaps/overlaps.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACK = HERE.parent
LIVE = PACK / "live"
QC = PACK / "qc"
REPO = HERE.parents[2]
FINAL = REPO / "05-exports" / "video-10-draft-v1.mp4"
SRT = REPO / "05-exports" / "video-10-draft-v1.srt"


def ts(t: float) -> str:
    ms = round(t * 1000)
    h, ms = divmod(ms, 3600000)
    m, ms = divmod(ms, 60000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def wrap(text: str, width: int = 42) -> list[str]:
    text = " ".join(text.strip().split())
    if not text:
        return []
    words = text.split(" ")
    lines = []
    cur = ""
    for w in words:
        trial = (cur + " " + w).strip()
        if len(trial) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if len(lines) > 2:
        # balance into two lines while keeping words
        total = len(text)
        mid = total // 2
        best = 0
        for i, ch in enumerate(text):
            if ch == " " and abs(i - mid) < abs(best - mid):
                best = i
        return [text[:best].strip(), text[best:].strip()]
    return lines


def main() -> None:
    tr_path = LIVE / "render-transcript-ep10.json"
    if len(sys.argv) > 1:
        tr_path = Path(sys.argv[1])
    data = json.loads(tr_path.read_text(encoding="utf-8"))
    segs = [s for s in data.get("segments", []) if str(s.get("text", "")).strip()]
    if not segs:
        raise SystemExit("no transcript segments")
    vdur = float(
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
    t_dur = float(data.get("duration") or vdur)
    total = max(vdur, t_dur)
    cues = []
    for i, s in enumerate(segs):
        start = float(s["start"])
        if i == 0:
            start = 0.0
        if cues:
            start = max(start, cues[-1]["end"])
        next_start = float(segs[i + 1]["start"]) if i + 1 < len(segs) else total
        end = max(start + 0.05, next_start)
        if i == len(segs) - 1:
            end = total
        text = " ".join(s["text"].split())
        lines = wrap(text)
        if not lines:
            continue
        cues.append(
            {
                "index": len(cues) + 1,
                "start": round(start, 4),
                "end": round(end, 4),
                "lines": lines,
            }
        )
    # clamp/adjust overlaps and exact coverage
    for i, c in enumerate(cues):
        if i == 0:
            c["start"] = 0.0
        if i > 0:
            c["start"] = max(c["start"], cues[i - 1]["end"])
        c["end"] = cues[i + 1]["start"] if i + 1 < len(cues) else total
        if c["end"] <= c["start"]:
            raise ValueError(f"cue {c['index']} invalid {c}")
    cues[-1]["end"] = total
    coverage = sum(c["end"] - c["start"] for c in cues)
    gaps = 0
    overlaps = 0
    prev = 0.0
    for c in cues:
        if abs(c["start"] - prev) > 0.002:
            gaps += 1
        prev = c["end"]

    blocks = []
    for c in cues:
        blocks.append(
            f"{c['index']}\n{ts(c['start'])} --> {ts(c['end'])}\n"
            + "\n".join(c["lines"])
            + "\n"
        )
    SRT.write_text("\n".join(blocks), encoding="utf-8")
    audit = {
        "source": tr_path.name,
        "whisper_segments": len(segs),
        "cues": len(cues),
        "video_duration_s": round(vdur, 3),
        "transcript_duration_s": round(t_dur, 3),
        "srt_end_s": round(cues[-1]["end"], 3),
        "coverage_s": round(coverage, 3),
        "coverage_pct": round(100.0 * coverage / total, 3),
        "gaps": gaps,
        "overlaps": overlaps,
        "max_lines_per_cue": max(len(c["lines"]) for c in cues),
        "srt_path": str(SRT.resolve()),
    }
    (QC / "srt-audit-ep10.json").write_text(
        json.dumps(audit, indent=2), encoding="utf-8"
    )
    print(json.dumps(audit, indent=2))
    if (
        gaps
        or overlaps
        or audit["coverage_pct"] < 99.9
        or audit["srt_end_s"] < total - 0.05
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
