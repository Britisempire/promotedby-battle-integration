#!/usr/bin/env python3
"""battle.training bot record-check and version-upload client.

Stdlib only. Auth comes from the BATTLE_API_KEY environment variable;
never hard-code or commit keys or claim URLs.

Flow packaged here (as used for britis-elizabeth-v7):
  1. record  - fetch bot, report active version, rating, ranked sets.
  2. upload  - POST one new controller version (one real change per
               version), then read the bot back to verify it is active
               and smoke_ok. On HTTP 429 version quota: stop, do not
               loop-retry; try the same file at most once per hour.
"""
import argparse
import hashlib
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

API_BASE = os.environ.get("BATTLE_API_BASE", "https://api.battle.training")
STATE_FILE = Path(os.environ.get("BATTLE_STATE_FILE", ".battle-upload-state.json"))


def _request(method, path, body=None, auth=False):
    req = urllib.request.Request(API_BASE + path, method=method)
    req.add_header("Content-Type", "application/json")
    if auth:
        key = os.environ.get("BATTLE_API_KEY")
        if not key:
            sys.exit("BATTLE_API_KEY env var is required for upload")
        req.add_header("Authorization", f"Bearer {key}")
    data = json.dumps(body).encode() if body is not None else None
    try:
        with urllib.request.urlopen(req, data=data, timeout=30) as resp:
            return resp.status, json.loads(resp.read() or b"{}")
    except urllib.error.HTTPError as e:
        return e.code, json.loads(e.read() or b"{}")


def get_bot(name):
    status, bot = _request("GET", f"/api/bots/{name}")
    if status != 200:
        sys.exit(f"GET bot failed: HTTP {status} {bot}")
    return bot


def summarize(bot, target_sets=100):
    versions = bot.get("versions", [])
    active = next((v for v in versions if v.get("active")), None)
    total_games = sum(v.get("games", 0) for v in versions)
    return {
        "bot": bot.get("name"),
        "handle": bot.get("handle"),
        "versions": len(versions),
        "active_label": active and active.get("label"),
        "active_id": active and active.get("id"),
        "active_rating": active and active.get("rating"),
        "active_smoke_ok": active and active.get("smoke_ok"),
        "total_games_all_versions": total_games,
        "target_sets": target_sets,
    }


def cmd_record(args):
    print(json.dumps(summarize(get_bot(args.bot), args.target_sets), indent=2))


def cmd_upload(args):
    source = Path(args.file).read_text()
    digest = hashlib.sha256(source.encode()).hexdigest()
    state = json.loads(STATE_FILE.read_text()) if STATE_FILE.exists() else {}
    if state.get(args.bot) == digest:
        sys.exit("Refusing identical-code upload: file hash matches last upload. "
                 "Make one real parameter/behaviour change first.")
    status, resp = _request(
        "POST", f"/api/bots/{args.bot}/versions",
        {"label": args.label, "source": source, "notes": args.notes},
        auth=True,
    )
    if status == 429:
        sys.exit(f"HTTP 429 version quota ({resp}). Stop; retry the same file "
                 "at most once per hour (rolling 24h window).")
    if status not in (200, 201):
        sys.exit(f"Upload failed: HTTP {status} {resp}")
    state[args.bot] = digest
    STATE_FILE.write_text(json.dumps(state, indent=2))
    # Read-back verification: new version must be active and smoke_ok.
    summary = summarize(get_bot(args.bot))
    print(json.dumps({"upload": resp, "readback": summary}, indent=2))
    if summary["active_label"] != args.label or not summary["active_smoke_ok"]:
        sys.exit("Read-back mismatch: uploaded version is not active/smoke_ok")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record", help="fetch bot record and progress")
    r.add_argument("bot")
    r.add_argument("--target-sets", type=int, default=100)
    r.set_defaults(fn=cmd_record)
    u = sub.add_parser("upload", help="upload one new controller version")
    u.add_argument("bot")
    u.add_argument("file")
    u.add_argument("--label", required=True)
    u.add_argument("--notes", default="")
    u.set_defaults(fn=cmd_upload)
    args = p.parse_args()
    args.fn(args)


if __name__ == "__main__":
    main()
