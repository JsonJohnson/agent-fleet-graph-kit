# Agent fleet starter kit

Templates, rules and small working scripts for running AI coding agents unattended, taken from three months of doing it
(September to December 2026) and cleaned up for reuse. The reasoning behind every piece is in the write-up:
<https://jsonj.net/writing/agent-fleets/>.

Nothing here depends on a particular agent product. The examples assume Linux with systemd user units and tmux, and an
agent CLI you can start non-interactively (shown as `agent-cli`; substitute your own).

## What is in it

| Path | What it is |
| --- | --- |
| `CHECKLIST.md` | The 12 things to have before leaving agents alone, in build order |
| `templates/RUN-CURRENT.md` | The one pointer file every session reads first |
| `templates/RUN-BRIEF.md` | A run brief: goal, lanes, stop line, what needs a human |
| `templates/HELD-QUESTIONS.md` | Decisions as questions with lettered answers, a recommendation and a default |
| `templates/HANDOFF.md` | The file rewritten every iteration so a fresh session loses nothing |
| `rules/AGENT-RULES.md` | A rules file for agents: explicit targets, `&&` gating, evidence labels, claims, verifiers |
| `scripts/orchestrator-start.sh` | Timer-driven launcher: start or resume the orchestrator only when it is safe |
| `scripts/usage-cap.sh` | Spend backstop with three exit states (0 flowing, 1 stopped, 2 could not measure) |
| `scripts/usage_ledger.py` | Books each rise in the usage meter to automation, one-off or unknown |
| `scripts/claim.sh` | Write claims per directory (claim, check, release) |
| `hooks/claim_guard.py` | A pre-tool-use hook that blocks writes into a directory another session holds |
| `systemd/` | User units and timers for the launcher and the cap |

## Quick start

1. Copy `templates/` somewhere stable (for example `~/runs/`) and fill in `RUN-BRIEF.md`.
2. Point `RUN-CURRENT.md` at it and set `status: ACTIVE`.
3. Edit the paths at the top of `scripts/*.sh`, copy `systemd/*` to `~/.config/systemd/user/`, then
   `systemctl --user daemon-reload && systemctl --user enable --now orchestrator-start.timer usage-cap.timer`.
4. Run `loginctl enable-linger $USER` so the units keep running when nobody is logged in.
5. Give every agent `rules/AGENT-RULES.md` (or merge it into your own instructions file).

## Two lessons baked into the launcher

- **`KillMode=process` on the launcher's service.** Without it, systemd kills the tmux server the oneshot just started
  the moment the script exits, and the orchestrator dies seconds after "starting".
- **Start the agent in a folder it already trusts.** An agent CLI that stops at a "trust this folder?" prompt inside a
  detached tmux session looks alive forever and does nothing. Start from a trusted folder and name the work directory
  in the prompt instead.

License: MIT (see `LICENSE`).
