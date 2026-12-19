#!/usr/bin/env bash
# orchestrator-start.sh: run by orchestrator-start.timer every 10 minutes. Starts or resumes the orchestrator only when
# the run is ACTIVE, none is alive, no hold is in place, the agent can authenticate, and today's start limit allows it.
set -uo pipefail
RUNS=$HOME/runs                                  # where RUN-CURRENT.md and the run files live
PTR=$RUNS/RUN-CURRENT.md
LOG=$RUNS/RUN-LOG.md
HOLD=$RUNS/HOLD                                  # written by usage-cap.sh (or by hand) to stop new starts
SESSION=orchestrator                             # tmux session name, also recorded in RUN-CURRENT.md
AGENT=${AGENT_CLI:-agent-cli}                    # your agent CLI; must accept a prompt non-interactively
MAX_STARTS_PER_DAY=6
STATE=$HOME/.local/state/orchestrator-start; mkdir -p "$STATE"
log() { printf -- '- %s START-TIMER: %s\n' "$(date '+%F %H:%M')" "$1" >> "$LOG"; echo "$1"; }

grep -q '^status: ACTIVE' "$PTR" 2>/dev/null || { echo "no ACTIVE run"; exit 0; }
tmux has-session -t "$SESSION" 2>/dev/null && { echo "orchestrator alive"; exit 0; }
[ -f "$HOLD" ] && { echo "HOLD present: $(cat "$HOLD")"; exit 0; }

# Fail loudly, not silently, when the credential stops working (an expired login once cost 18 hours).
if ! timeout 90 "$AGENT" -p "Reply with the single word OK." 2>&1 | grep -q OK; then
  log "AUTH FAILED: not starting. Re-run the credential setup, then the timer resumes on its own."
  exit 1
fi

cnt_file=$STATE/starts-$(date +%F); cnt=$(cat "$cnt_file" 2>/dev/null || echo 0)
[ "$cnt" -ge "$MAX_STARTS_PER_DAY" ] && { log "start limit reached today; not starting"; exit 1; }
echo $((cnt + 1)) > "$cnt_file"

PROMPT="You are the orchestrator. Read $PTR, then the brief, log, handoff and held questions it names. Resume the run
exactly per the brief. Log every tick, rewrite the handoff every iteration, never stop before the stop line."
# Start in a folder the agent already trusts ($RUNS here), never in an untrusted repo: a trust prompt in a detached
# session looks alive and does nothing. Name the work directory in the brief instead.
tmux new-session -d -s "$SESSION" -c "$RUNS" "$AGENT" "$PROMPT" \
  && log "orchestrator started (start $((cnt + 1)) today)" || { log "tmux new-session failed"; exit 1; }
