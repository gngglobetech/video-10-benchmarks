# Secondary pricing corroboration — fetched 2026-12-22

Source: https://www.requesty.ai/blog/deepseek-v4-1-flash-1214
Title: "DeepSeek V4.1 Flash 1214: pricing, API access and what changed"
Author: Daniel Van den Berghe; published 2026-12-15, updated 2026-12-15 (page metadata via webfetch).

Supports (independent secondary check of official rates):
- `deepseek-flash` routes to DeepSeek-V4.1-Flash-1214 automatically; no opt-in.
- Off-peak per 1M tokens: cache miss $0.15, cache hit $0.003, output $0.60.
- Peak rates exactly double: $0.30 / $0.006 / $1.20.
- Peak hours: 01:00–04:00 and 06:00–10:00 UTC Mon–Fri, excluding Chinese public holidays;
  all other hours incl. weekends off-peak.
- Context 1M, max output 384K, image input; cache enabled by default.
- Rate-limit docs allow 2,500 concurrent `deepseek-flash` requests per account.
- License MIT for 1214 weights; vendor-reported benchmark claims are secondary (not used as
  performance claims for this local rig).

Caveat: secondary/undated beyond 2026-12-15; primary official pricing page re-fetched 2026-12-22
(`references/deepseek-pricing-2026-12-22.md`) is authoritative for all rates/concurrency.
