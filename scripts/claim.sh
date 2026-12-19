#!/usr/bin/env bash
# claim.sh: write claims per directory. A claim is a file (SESSION-CLAIM.md, add it to .gitignore) holding the session
# id, scope and expiry. hooks/claim_guard.py enforces it for agents.
#   claim.sh claim <dir> "<scope>" [hours]   claim.sh check <dir>   claim.sh release <dir>
set -euo pipefail
SESSION=${AGENT_SESSION_ID:?set AGENT_SESSION_ID to this session\'s id}
cmd=${1:?claim|check|release}; dir=$(realpath "${2:?directory}"); f=$dir/SESSION-CLAIM.md
holder() { sed -n 's/^session: //p' "$f" 2>/dev/null; }
expired() { [ "$(date +%s)" -ge "$(sed -n 's/^expires_epoch: //p' "$f")" ]; }
case $cmd in
  check)
    if [ -f "$f" ] && ! expired && [ "$(holder)" != "$SESSION" ]; then echo "HELD by $(holder): $(sed -n 's/^scope: //p' "$f")"; exit 3; fi
    echo "OK $dir"; exit 0;;
  claim)
    "$0" check "$dir" >/dev/null || { echo "HELD by $(holder)"; exit 3; }
    hours=${4:-4}
    printf 'session: %s\nscope: %s\nexpires: %s\nexpires_epoch: %s\n' "$SESSION" "${3:-unspecified}" \
      "$(date -d "+${hours} hours" -Iminutes)" "$(date -d "+${hours} hours" +%s)" > "$f"
    echo "CLAIMED $dir for ${hours}h";;
  release)
    [ "$(holder)" = "$SESSION" ] && rm -f -- "$f" && echo "RELEASED $dir" || echo "not held by this session";;
  *) echo "usage: claim.sh claim|check|release <dir>"; exit 64;;
esac
