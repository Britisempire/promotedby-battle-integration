# Operating workflow (as run for britis-elizabeth-v7)

1. **Pre-check:** `battle_client.py record <bot>` — note total ranked sets,
   active version label/id, rating, games. If sets ≥ target (100), stop.
2. **One real change:** copy the active controller, change exactly one
   parameter (e.g. `STICKY 3.5 -> 3.6`). Static-check the diff is a single
   line and contains no network/process/eval calls.
3. **Local gate:** run the official SDK local test (season s3, seeds 20,
   opponents brawler/holder/random/hunter = 160 games). Upload only if
   win rate ≥ 95% and tick errors = 0.
4. **Upload:** `battle_client.py upload ... --label v7-tune-N --notes "..."`.
   The client refuses identical-code re-uploads by hash.
5. **Read back:** confirm the new version is `active=true`, `smoke_ok=true`,
   draft unchanged, and record rating/games/sets as evidence.
6. **Quota (HTTP 429 `versions per day`):** rolling 24h window, slots free
   gradually — not a midnight reset. Stop uploading, keep preparing locally,
   retry the same file at most once per hour. Never loop-retry.
7. **Hard rules:** no payment, no official cup entry (one account per
   person/team), no duplicate promotedby submission
   (`sub_q0g5lcn1f2nj36sn` already pending), secrets only via env vars.

Evidence trail from the real run: tune-1 … tune-49 uploaded and read back
this way (58/100 ranked sets, active `v7-tune-49` rating 1273 at upload);
tune-50 passed the local gate 160-0-0 but hit the 429 quota.
