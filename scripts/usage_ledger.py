#!/usr/bin/env python3
"""usage_ledger.py: run every 15 minutes. Books each rise in the usage meter to `automation` (an orchestrator was
alive), `oneoff` (none was) or `unknown` (could not tell). Unknown counts as automation for stop lines, so attribution
errors push toward stopping, never toward spending."""
import json, pathlib, subprocess, sys, time

SNAPSHOT = pathlib.Path.home() / ".local/state/usage-snapshot.json"   # {"weekly_pct": float, "captured_at": epoch}
LEDGER = pathlib.Path.home() / "runs/usage-ledger.jsonl"
STATE = pathlib.Path.home() / ".local/state/usage-ledger-last.json"
SESSION = "orchestrator"

def orchestrator_alive() -> bool | None:
    try:
        return subprocess.run(["tmux", "has-session", "-t", SESSION], capture_output=True, timeout=10).returncode == 0
    except Exception:
        return None

def main() -> int:
    try:
        snap = json.loads(SNAPSHOT.read_text())
        pct = float(snap["weekly_pct"])
    except Exception as exc:
        print(f"UNKNOWN: cannot read {SNAPSHOT}: {exc}", file=sys.stderr)
        return 2
    last = json.loads(STATE.read_text()) if STATE.exists() else {"weekly_pct": pct}
    delta = round(pct - float(last["weekly_pct"]), 2)
    if delta < 0:                       # the weekly window reset
        delta = pct
    alive = orchestrator_alive()
    bucket = "unknown" if alive is None else ("automation" if alive else "oneoff")
    if delta > 0:
        with LEDGER.open("a") as fh:
            fh.write(json.dumps({"t": int(time.time()), "delta": delta, "bucket": bucket, "weekly_pct": pct}) + "\n")
    STATE.write_text(json.dumps({"weekly_pct": pct}))
    print(f"weekly {pct}% (+{delta} -> {bucket})")
    return 0

if __name__ == "__main__":
    sys.exit(main())
