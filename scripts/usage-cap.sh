#!/usr/bin/env bash
# usage-cap.sh: run by usage-cap.timer every 5 minutes. A mechanical spend backstop, not an instruction.
# Exit 0 = flowing, 1 = stopped at the cap, 2 = could not measure (treated as HOLD: cannot measure means do not spend).
set -uo pipefail
RUNS=$HOME/runs
HOLD=$RUNS/HOLD
LOG=$RUNS/RUN-LOG.md
SNAPSHOT=${USAGE_SNAPSHOT:-$HOME/.local/state/usage-snapshot.json}   # {"weekly_pct": 12.0, "captured_at": <epoch>}
HOLD_AT=${HOLD_AT:-17}      # no new spawns from here
STOP_AT=${STOP_AT:-20}      # stop the orchestrator here
MAX_AGE=2700                # a reading older than 45 minutes counts as no reading
SESSION=orchestrator
log() { printf -- '- %s CAP: %s\n' "$(date '+%F %H:%M')" "$1" >> "$LOG"; echo "$1"; }

read -r pct age < <(python3 -c "import json,time;d=json.load(open('$SNAPSHOT'));print(d['weekly_pct'],int(time.time()-d['captured_at']))" 2>/dev/null || echo "x 999999")
if [ "$pct" = x ] || [ "$age" -gt "$MAX_AGE" ]; then
  [ -f "$HOLD" ] || { echo "no fresh usage reading" > "$HOLD"; log "HOLD: usage reading missing or ${age}s old"; }
  exit 2
fi
if python3 -c "import sys; sys.exit(0 if $pct >= $STOP_AT else 1)"; then
  echo "weekly $pct% >= $STOP_AT%" > "$HOLD"
  tmux has-session -t "$SESSION" 2>/dev/null && tmux kill-session -t "$SESSION" && log "STOP: weekly $pct%: stopped $SESSION"
  exit 1
fi
if python3 -c "import sys; sys.exit(0 if $pct >= $HOLD_AT else 1)"; then
  [ -f "$HOLD" ] || { echo "weekly $pct% >= $HOLD_AT%" > "$HOLD"; log "HOLD: weekly $pct%: no new spawns"; }
  exit 0
fi
[ -f "$HOLD" ] && rm -f -- "$HOLD" && log "HOLD lifted: weekly $pct%"
exit 0
