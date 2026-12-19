# RUN BRIEF: <name> (<date>)

## Goal and stop line
<One paragraph: what "done" means, checkable by a script or a person in five minutes.>
Stop line (the run closes only when ALL are verified):
1. <checkable item>
2. <checkable item>

## Lanes
| Lane | Scope | Effort | Box |
| --- | --- | --- | --- |
| A | <one area of work> | medium | 45 min |
| V | verifier: reviews each diff against its task before merge | high | 40 min |
Cap: at most <N> lanes at once. Each lane is respawned fresh from this brief and the log after its box.

## Budget
- Stop line: <for example: weekly 20% for this run>. Read the meter every tick. Spawn nothing new past <hold %>.
- Pace: spread the budget over the run; add a lane only when behind pace.

## What waits for a human (only this step waits; everything else continues)
- Sending anything outward, spending money, publishing, deleting data, root, production deploys.

## Rules
- See AGENT-RULES.md. Questions never block work: apply the recommended answer, mark it overridable, record it in
  HELD-QUESTIONS.md.
- Every result is checked (git, a gate, a test) before the log calls it done.
- Log one line per tick: budget, lanes, what each is doing, what landed.

## Files
log, handoff and held questions: see RUN-CURRENT.md.
