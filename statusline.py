#!/usr/bin/env python3
"""A Claude Code status line that shows the quota and records it in quota.jsonl, where ./loop reads it."""
import json, os, sys, time
from pathlib import Path

OUT = Path(os.environ.get("LOOP_QUOTA_FILE") or Path(__file__).resolve().parent / "quota.jsonl")


def main():
    d = json.load(sys.stdin)
    limits = d.get("rate_limits") or {}
    row = {"ts": time.time(), "session": d.get("session_id"), "cost": (d.get("cost") or {}).get("total_cost_usd"), "rate_limits": limits}
    if limits or row["cost"]:
        if OUT.exists() and OUT.stat().st_size > 50_000_000:
            os.replace(OUT, OUT.with_suffix(".old.jsonl"))
        with open(OUT, "a") as f:
            f.write(json.dumps(row) + "\n")
    week, five = ((limits.get(k) or {}).get("used_percentage") for k in ("seven_day", "five_hour"))
    say = lambda v: "?" if v is None else f"{v:.0f}%"
    print(f"{(d.get('model') or {}).get('display_name', '?')} | week {say(week)} | five-hour {say(five)}")


if __name__ == "__main__":
    main()
