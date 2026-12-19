#!/usr/bin/env python3
"""CHALLENGE-001 Part A — v1 -> v2 adapter."""
import argparse, hashlib, json, os, sys, urllib.request, urllib.error
from datetime import datetime, timezone

def map_entry(n, now):
    core = {
        "schema": "mados.nuggets.v2",
        "channel": n["channel"],
        "title": n["title"],
        "source": {"canonical_path": n["canonical_path"], "url": n.get("url") or None},
        "provenance": {"acquisition": {"campaign": "CHALLENGE-001", "phase": "V1-REPRICE", "host": "ATLAS", "run": now}},
        "priority": "TIER_1_UTILITY",
        "relevance_score": n["relevance_score"],
        "build_suggestion": n.get("build_suggestion") or "adapter-minted from v1 feed; operator triage pending",
        "lifecycle": "TRIAGED",
        "verdict": None,
        "authority": "NONE",
        "intaked_at": now,
    }
    sha = n.get("sha256")
    if not (isinstance(sha, str) and len(sha) == 64 and all(c in "0123456789abcdef" for c in sha)):
        sha = hashlib.sha256(json.dumps(core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    core["sha256"] = sha
    core["id"] = f"nugget-{sha[:10]}"
    return core

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--feed", default=os.path.expanduser("~/declanos/srv/nuggets/nuggets.json"))
    ap.add_argument("--endpoint", default="http://127.0.0.1:8411/v1/nuggets/batch")
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args()
    feed = json.load(open(a.feed, encoding="utf-8"))
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entries = [map_entry(n, now) for n in feed["nuggets"]]
    if a.dry_run:
        json.dump(entries, sys.stdout, indent=2); print(); return
    payload = entries  # reference endpoint signature: list[dict]
    req = urllib.request.Request(a.endpoint, data=json.dumps(payload).encode(),
                                 headers={"Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=15) as r: print(r.status, r.read().decode())
    except urllib.error.HTTPError as e:
        print(e.code, e.read().decode()); sys.exit(1)

if __name__ == "__main__":
    main()
