# Roadmap: the graph as a package

**Planned, not built.** Today this repository holds templates, rules, small scripts, and the
[description of the graph](docs/graph/README.md). The programs that run the graph are not in it. This page says what the
package is meant to be. There are no dates.

## First version

The smallest set that is useful by itself, on one computer, without a GPU:

| Part | What it is for |
| --- | --- |
| Setup | Measures the computer, says how much work fits, puts the other parts in place, and takes them out again |
| Test queue and test gate | Runs the full tests one after another, with a limit on the load |
| Guardrails | Checks what an agent is about to do and refuses what no agent may do |
| Preflight check | A cheap look before a verifier starts |
| Next step | Says what to start now, for whom, and why |
| Live page | The graph with the work in it, on your own computer |
| Roles | Short texts for the builder, the verifier and the orchestrator |
| A worked example | One small change, from the task to the release |

## After that

- Automatic replanning, failure reports, failure triage, flaky tests, the audit trail and one way to release.
- The sandbox, and a program that starts agents by itself. The sandbox gets an independent check first.
- Adapters for harnesses. [Wilbur](docs/harness/wilbur.md) is the worked example. The graph should work with any agent
  that has a command line.

## Not in the package

The [swarm](https://jsonj.net/swarm/), a group of agents without an orchestrator, is separate code and is not part of this
kit.

## Settings and setup

Everything that belongs to one person's machines should be a setting, in one file:

- **Machines:** names, labels, roles, how many test runs at once, how much load.
- **Hardware:** graphics cards, or none. Without a card the step for GPU jobs is not drawn.
- **Projects and folders:** where they are, how they are tested, and whether their names may be shown.
- **Models and harness:** which one builds and which one verifies.
- **Limits:** agents at once, time box, tries, new plans, budget.
- **Page:** title, texts, address. By default it is only for your own computer, and nothing is uploaded.
- **Rules:** what goes out by itself, and what asks first. By default a release asks.
- **Privacy:** folders that are never read, words that are never shown.

The setup program should find what it can, ask a few questions with a default for each, and never search the network by
itself.

An example of the file: [`docs/graph/settings.proposal.toml`](docs/graph/settings.proposal.toml). It is a proposal. No
program reads it yet.

## Systems

| System | Plan |
| --- | --- |
| Linux with systemd | Everything |
| macOS | Less, see below. Nothing has been run on a Mac yet |
| Windows | Not planned |

What macOS would do without, and why:

| Part | On macOS | Why |
| --- | --- | --- |
| Page, preflight check, next step | The same | Plain Python and git |
| Guardrails | Nearly the same | A few checks read `/proc`, which macOS doesn't have |
| Test queue | No memory limit for a test run, and a run ends when you log out | On Linux systemd does both |
| Sandbox | Not there | It is built on bubblewrap and Linux namespaces |
| Starting agents by itself | Off | It needs the sandbox |
| Setup | Measures less, other timers | macOS has `launchd` instead of systemd |

Windows is not planned because the test queue, the sandbox and the timers are built on Linux functions.

## Open

- The names and defaults in the settings file.
- How an adapter for a harness looks: how to start it, how to read its answer, its log, and how to ask the guardrails.
- How much of the test queue works on a Mac.
- How well a local model does as builder and as verifier. That has not been measured here.
