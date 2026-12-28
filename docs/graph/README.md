# The graph

A **graph** is the fixed way of every change: steps, the ways between them, and a rule for each way.
This folder describes the graph that my agents work by. You can watch it run at <https://jsonj.net/graph/>.

| File | What it is |
| --- | --- |
| [`graph.json`](graph.json) | The graph as data: 9 steps, 19 ways, and the parts around them |
| [`check_graph.py`](check_graph.py) | Checks that every result has a next step and every circle has an end |
| `graph-light.svg`, `graph-dark.svg` | The main ways as a drawing |
| `live-graph.webp` | A picture of the live page, 28 December 2026 |

These are documents and data. The programs that run the graph are not in this repository. The
[roadmap](../../ROADMAP.md) says what is planned.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="graph-dark.svg">
  <img src="graph-light.svg" width="440" alt="The main ways of a change: human oversight, orchestrator, builder agents, verifier agents, test queue, test gate, merge, release. Failures go back to the orchestrator.">
</picture>

Filled boxes are agents, plain boxes are programs, the dashed box is a person. Dashed lines go back. The four ways
of the GPU jobs and the two for "inconclusive" are left out here. The next drawing has all of them.

## All steps and ways

```mermaid
flowchart TD
  you(["Human oversight"]) -->|"goal"| orch["Orchestrator"]
  orch -->|"task"| build["Builder agents"]
  orch -->|"stop"| you
  build -->|"handoff"| check["Verifier agents"]
  build -->|"timeout"| orch
  build -->|"GPU job request"| queue["Test queue"]
  check -->|"pass"| queue
  check -->|"fail"| orch
  check -->|"inconclusive"| orch
  queue -->|"slot"| gate["Test gate"]
  queue -->|"GPU"| gpu["GPU jobs"]
  gpu -->|"result"| build
  gpu -->|"broken"| orch
  gate -->|"pass"| merge["Merge"]
  gate -->|"feedback loop: revised brief"| orch
  gate -->|"inconclusive: retry"| queue
  gate -->|"retry limit (3): replan"| orch
  merge -->|"merged"| release(["Release"])
  merge -->|"conflict"| orch
```

## Who decides at each step

An agent judges. A program counts, waits and refuses. A person sets the limits.

| From | Result | Goes to | Who decides |
| --- | --- | --- | --- |
| Human oversight | goal | Orchestrator | A person |
| Orchestrator | task | Builder agents | An agent. A program suggests what is next |
| Orchestrator | stop | Human oversight | The work is used up, a budget line is reached, or a person sets a hold |
| Builder agents | handoff | Verifier agents | An agent says it is done. A program does the preflight check |
| Builder agents | timeout | Orchestrator | The clock: 45 minutes |
| Builder agents | GPU job request | Test queue | An agent asks. A program refuses a job that asks for too much |
| Verifier agents | pass | Test queue | A different agent than the builder |
| Verifier agents | fail | Orchestrator | A different agent than the builder |
| Verifier agents | inconclusive | Orchestrator | A different agent than the builder |
| Test queue | slot | Test gate | A program: a slot is free and the load is low enough |
| Test queue | GPU | GPU jobs | A program: a card is free |
| Test gate | pass | Merge | A program: the exit code, for this exact commit |
| Test gate | fail | Orchestrator | A program: the exit code |
| Test gate | inconclusive | Test queue | A program: the run could not measure |
| Test gate | third failure in a row | Orchestrator | A program that counts |
| GPU jobs | result | Builder agents | A program delivers it. The agent looks at the result |
| GPU jobs | broken | Orchestrator | A program: the job ended with a fault |
| Merge | merged | Release | Git: the join is clean |
| Merge | conflict | Orchestrator | Git: two changes touched the same lines |

A release goes out by itself where my rules allow it. Otherwise it waits for a person. Not every step starts by
itself: in some projects the orchestrator still starts the merge by hand, after a check and a green test run.

## Where the loops end

A way back is only sound when something ends it.

| Way back | What ends it |
| --- | --- |
| Verifier fails a change, or can't tell | 3 times, then a new plan |
| Test gate fails | 3 in a row, then a new plan |
| Test gate gave no clear answer | 3 runs, then a new plan |
| Merge conflict, broken GPU job | 3 times, then a new plan |
| Timeout of a builder | No count. Each fresh agent has 45 minutes, and the budget of the run ends them all |
| GPU result back to the builder | The builder's own 45 minutes |
| New plan | A second one comes after all other work. The third and fourth make the task smaller. At the fifth, or at 15 failures without a pass, the change leaves the list and a person is told once |

A **new plan** has to say in one line what is different from the last one. More tries of the same idea only polish a
wrong one.

## What a failure does

1. The result is written down: fail, or inconclusive. Inconclusive never counts as a pass.
2. It goes to the orchestrator, not straight back to the builder.
3. A failed test run brings a **failure report**: the first error, a few lines of the log, the command to see it
   again, and what changed since the last green run. It holds evidence, never the rejected solution.
4. **Failure triage** gives the failure one cause: the task, the builder, the verifier, the tools or the machine. The lesson goes
   to the one who caused it. Without evidence the cause stays open.
5. A fresh builder starts with a revised brief.
6. After the third failure in a row nothing is tested again without a new plan.

## The parts around the steps

"Runs" means in use on 28 December 2026.

| Part | What it does | State |
| --- | --- | --- |
| Preflight check | A small program looks at a finished change before a verifier starts. It says how deep the check must be | Runs |
| Independent review | The last pass must come from a verifier who has judged this change twice at most | Runs |
| Job routing (CPU or GPU) | Each job says what it needs. A GPU job never falls back to the processor in silence | Runs. Some older test starters don't name their kind yet |
| Flaky tests | Finds tests that were green and red on the same commit | Runs |
| Failure triage | One cause for each failure | Runs |
| Failure report | One page of evidence that travels back with a failed change | Runs |
| Automatic replanning | Sends a change back after the third failure in a row. Nobody has to notice it | Runs |
| Integration test | Tests the joined state of a release, not only each change alone | Runs |
| Audit trail | One record per change, from the wanted result to the release | Runs since 28 December 2026. Older changes have no record |
| Guardrails | A program that checks what an agent is about to do and refuses what no agent may do | Runs |
| Sandbox | A closed room for one agent: one copy of one project, no keys. Only the changed lines come out | Runs for agents that the start program starts |
| Monitoring | A program looks at the whole run without an AI model. It speaks only when something is new or stuck | Runs |
| Escalations | What only a person can decide, each with a recommended answer | Runs |
| Maintenance | Looks for unused code, old notes and slow test steps. At most one job a day, proposals only | Runs |

The work is spread over three machines: a build server, a test server and a laptop. The laptop is where I steer from.
The live page also lists a "Windows build VM". That is a virtual machine on the build server, not a fourth machine.

## The live page

[![The live page on 28 December 2026: a card for each step with the work in it, the ways between them, and below that the platform controls, the resources, the loops, the figures of the last 7 days and the event log](live-graph.webp)](https://jsonj.net/graph/)

The page only shows. It can't start or stop anything. It shows numbers instead of the names of the work. A few projects
are named, the rest is called "Other work".

## Fields of `graph.json`

| Field | Meaning |
| --- | --- |
| `start`, `ends` | The first step, and the steps where a change may end |
| `after` | What happens after the last try: the step it goes to, and what ends that |
| `nodes` | The steps. `id` is the key, `title` the name, `kind` is `person`, `agent` or `code`, `results` lists every result it can give, `stop` says when it ends |
| `edges` | The ways. `from`, `to`, and `on`: the result that takes this way. `label` is its name in words |
| `limit`, `then` | On a way: how many tries, and what comes after them |
| `ends_by` | On a way without a count: what ends it |
| `marks` | The parts around the steps. `on` names the way it stands on, or `near` a step. `state` is `live`, `building` or `ready` |
| `does`, `why`, `gets`, `gives`, `fails` | Five short texts: what it does, why it is there, what goes in, what comes out, what a failure does |

The key `unknown` in `results` and `on` is the result called "inconclusive" in the texts. "I" in the texts is me, the
owner of this graph. The numbers in `why` are from my own runs, and stand on the [live page](https://jsonj.net/graph/)
behind each step and way.

## Check a graph

It needs Python and nothing to install. Tried with Python 3.11 and 3.12. From this folder:

```sh
python3 check_graph.py graph.json
```

It answers:

```text
every result has a next step, every step has a way to an end, every circle has a limit or says what ends it
```

After that it lists every way back that has no count, with the reason it gives. Exit code 0 is sound, 1 is not, 2 means
it could not read the file. It works on your own file too. It checks the definition. It can't check that your programs
keep to it.

## Old and new names

Some of my write-ups and pictures still use the older names.

| Old | New |
| --- | --- |
| Me | Human oversight |
| Builders, Verifiers | Builder agents, Verifier agents |
| Waiting | Test queue |
| Quick check | Preflight check |
| Fresh look | Independent review |
| Unsteady tests | Flaky tests |
| Cause | Failure triage |
| Failure packet | Failure report |
| New plan by itself | Automatic replanning |
| Release check, joint test | Integration test |
| Record of each change | Audit trail |
| Guard | Guardrails |
| Sealed workspace | Sandbox |
| Watcher | Monitoring |
| Decisions for me | Escalations |
| Upkeep | Maintenance |
| Unknown (a verdict or test run) | Inconclusive |

## Read more

- [The swarm](https://jsonj.net/swarm/), live and as a replay: agents without an orchestrator. It is separate code, not part of
  this graph or this kit
- [Loop and graph engineering for AI agents](https://jsonj.net/writing/loops-and-graphs/)
- [What is a software factory?](https://jsonj.net/writing/software-factory/)
- [AI agent swarm or graph? What the tests say](https://jsonj.net/writing/graph-or-swarm/)
- [Testing AI agents with fixed cases and known answers](https://jsonj.net/writing/testing-agents/)
- [How to cancel a job and leave nothing behind](https://jsonj.net/writing/stopping-a-job/)
- [Green tests that tested the wrong thing](https://jsonj.net/writing/green-wrong-test/)
- [What the graph needs from a harness, with Wilbur as the example](../harness/wilbur.md)
