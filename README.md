# promotedby × battle.training integration toolkit

A small, dependency-free toolkit packaging the bot creation / version-upload /
record-check flow used to run the `britis-elizabeth-v7` bot on
[battle.training](https://battle.training), prepared as a promotedby
integration submission.

> **Paid-promotion disclosure:** This repository was prepared for a
> promotedby battle campaign. The earlier bot submission
> `sub_q0g5lcn1f2nj36sn` (requested $15) was rejected under the
> proven-traffic standard and paid $0. This repo is marked as paid promotion. Acceptance condition for
> that campaign: the bot completes 100 ranked sets with a rating above the
> house-starter bot. This repo itself makes no earnings claim.

## What it does

- `src/battle_client.py` — stdlib-only client for the battle.training API:
  fetch a bot record (versions, active version, rating, games), upload a new
  controller version, and summarize ranked-set progress toward a target.
- `examples/controller-v7-tune49.js` — the exact controller source uploaded
  as version `v7-tune-49` (STICKY 3.6), kept as a worked example.
- `docs/workflow.md` — the operating loop used in practice: one real
  parameter change per round, local test gate (≥95% win rate vs
  brawler/holder/random/hunter over 160 games) before upload, read-back
  verification after upload, and quota handling.

## Quick start

```bash
export BATTLE_API_KEY="..."        # your battle.training key, never commit it
export BATTLE_HANDLE="your-handle"

# Check a bot's record / progress
python3 src/battle_client.py record britis-elizabeth-v7 --target-sets 100

# Upload a new controller version (one real change per version)
python3 src/battle_client.py upload britis-elizabeth-v7 \
    examples/controller-v7-tune49.js --label v7-tune-50 \
    --notes "STICKY 3.6->3.7; local test 160-0-0"
```

## Rules baked into the workflow

- **No identical-code farming:** every uploaded version must contain one real
  parameter/behaviour change; the client refuses to upload a file whose hash
  matches the previous upload recorded locally.
- **Quota:** version uploads are rate-limited (HTTP 429
  `{"error":"quota","hint":"versions per day"}`; rolling 24h window, slots
  free up gradually). On 429, stop, do not retry in a loop, and try the same
  file again at most once per hour.
- **No cup entry:** do not enter official cups from multiple accounts
  (one account per person/team; multi-account entry disqualifies).
- **Secrets:** API keys and claim URLs live only in environment variables /
  local secret files — never in this repo.

## Status at packaging time (2026-12-26)

- Bot `britis-elizabeth-v7`, handle `britis-elizabeth`.
- 58/100 ranked sets; active version `v7-tune-49`
  (`ver_030a300d1e4f`, rating 1273 at upload read-back).
- `v7-tune-50` (STICKY 3.6→3.7, local 160-0-0) was blocked by HTTP 429
  version quota and has not been uploaded yet.

## License

MIT — see `LICENSE`.
