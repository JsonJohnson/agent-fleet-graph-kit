# Agent fleet starter kit

Templates, rules and small working scripts for running AI coding agents unattended, taken from three months of doing it
(September to December 2026) and cleaned up for reuse. The reasoning behind every piece is in the write-up:
<https://jsonj.net/writing/agent-fleets/>.

It also holds the description of the graph that my agents work by: the steps, the ways between them, and a rule for each
way. You can watch that graph at <https://jsonj.net/graph/>. The programs that run it are not in this repository; the
[roadmap](ROADMAP.md) says what is planned.

There is also a small swarm: agents that share a board and have no orchestrator. You can watch it at
<https://jsonj.net/swarm/>. It is separate code and not part of this kit.

The kit is not tied to one agent product. Only `hooks/claim_guard.py` expects the tool names of Claude Code (`Write`,
`Edit`, `Bash`); change them for another one. The examples assume Linux with systemd user units and tmux, and an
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
| `docs/graph/` | The graph: [description](docs/graph/README.md), the same as data (`graph.json`), a check for it, and drawings |
| `docs/harness/wilbur.md` | [What a graph needs from a harness](docs/harness/wilbur.md), with Wilbur as the worked example |
| `ROADMAP.md` | [The graph as a package](ROADMAP.md): planned, not built |

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/graph/graph-dark.svg">
  <img src="docs/graph/graph-light.svg" width="400" alt="The main ways of a change: human oversight, orchestrator, builder agents, verifier agents, test queue, test gate, merge, release. Failures go back to the orchestrator.">
</picture>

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

## More

- <https://jsonj.net/> and the live graph: <https://jsonj.net/graph/>
- The swarm, live and as a replay: <https://jsonj.net/swarm/> (separate code, not in this kit)
- [Running unattended AI agent fleets](https://jsonj.net/writing/agent-fleets/)
- [Loop and graph engineering for AI agents](https://jsonj.net/writing/loops-and-graphs/)
- [What is a software factory?](https://jsonj.net/writing/software-factory/)
- [AI agent swarm or graph? What the tests say](https://jsonj.net/writing/graph-or-swarm/)
- [Testing AI agents with fixed cases and known answers](https://jsonj.net/writing/testing-agents/)
- [How to cancel a job and leave nothing behind](https://jsonj.net/writing/stopping-a-job/)
- [Green tests that tested the wrong thing](https://jsonj.net/writing/green-wrong-test/)
- [Harness engineering](https://jsonj.net/writing/harness-engineering/)
- [Wilbur](https://github.com/JsonJohnson/wilbur), a local agent harness for the terminal and VS Code, driven entirely by
  models on your own GPU. Open source.

License: MIT (see `LICENSE`).
