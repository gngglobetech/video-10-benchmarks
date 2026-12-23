# Chapter timestamps — VIDEO 10 draft v1 (How Fast Is DeepSeek-V4.1-Flash on Tesla V100? I Measured Everything)

Runtime: **13:55** (835.50 s) · 1920×1080 · 30 fps · H.264/AAC 48 kHz stereo

| Start | Chapter | Measured chapter span | WPM | TTS speed | Cards |
|---|---|---|---|---|---|
| 0:00 | Cold open: the performance claim | 0:00–0:45 (45.22 s) | 142.7 | 1.00× | 2 |
| 0:45 | Method, harness disclosure, version card | 0:45–2:12 (87.23 s) | 135.8 | 1.00× | 2 |
| 2:12 | Prompt reading: 660 @2K, 1,085 @8K, 1,672–1,755 deep | 2:12–3:26 (73.23 s) | 145.5 | 1.00× | 2 |
| 3:26 | Decode: structured vs ordinary text | 3:26–5:37 (130.96 s) | 135.6 | 1.11× | 3 |
| 5:37 | Caching and prompt reuse | 5:37–7:21 (104.72 s) | 137.0 | 1.04× | 3 |
| 7:21 | Five days of real work | 7:21–9:21 (119.95 s) | 137.1 | 1.11× | 3 |
| 9:21 | Concurrency, cold start, limits | 9:21–10:54 (92.54 s) | 136.5 | 1.07× | 2 |
| 10:54 | Honest caveats | 10:54–11:52 (57.80 s) | 139.6 | 1.00× | 2 |
| 11:52 | the Gap | 11:52–13:55 (123.86 s) | 136.8 | 1.09× | 3 |

YouTube description timestamps (draft):
```
0:00 Cold open: the performance claim
0:45 Method, harness disclosure, version card
2:12 Prompt reading: 660 @2K, 1,085 @8K, 1,672–1,755 deep
3:26 Decode: structured vs ordinary text
5:37 Caching and prompt reuse
7:21 Five days of real work
9:21 Concurrency, cold start, limits
10:54 Honest caveats
11:52 the Gap
```

Measurements: NO fixed 800s slot grid; timeline = measured Kokoro chunk durations + natural 0.25 s paragraph gaps + 0.40 s chapter breaths + 1.0 s closing hold. Max narration silence = 1.0 s. Whisper-measured start checks are in QC-ep10-v1.md.

