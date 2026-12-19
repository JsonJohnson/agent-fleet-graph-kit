# Rules for unattended agents

Give these to every agent (merge them into your agent's instructions file). Each rule is short because each one is
the fix for a specific failure.

## 1. Explicit targets only
Anything that stops, kills, deletes, resets or overwrites names its exact target, taken from a listing made just before.
- Do: `kill <pid>`, `rm <exact path>`, `git add <paths>`, `git commit -- <paths>`, `git revert <sha>`, a named unit.
- Never without a human's explicit OK: `pkill -f`, `killall`, glob deletes, `git add -A`, `git commit -a`,
  `git reset --hard`, `git clean`, `git stash` in a shared tree, `find ... -delete`, SQL UPDATE/DELETE without a key.
- Why: a `pkill -f` pattern once matched the agent's own shell and killed a deploy halfway.

## 2. Gate with `&&`, never `;`
A commit, push or deploy runs only if the checks before it passed.
- Why: steps chained with `;` once pushed code whose checks had just failed.

## 3. Label every claim
- **VERIFIED**: checked just now; give the command and its output.
- **UNKNOWN**: could not check; say why. Never round it to OK or to broken.
- **ASSUMED**: inferred or remembered; say what would confirm it.
An unlabelled claim reads as verified, so the label is mandatory.

## 4. Prove a negative can find a positive
A check that could not run looks exactly like a check that found nothing. Before trusting "nothing found", run the same
check against something known to match.

## 5. Claim before you write
Before editing a directory, claim it (`claim.sh claim <dir>`). If another session holds it, do not edit: write a note in
that project's handoff inbox and return to your own work.

## 6. Commits name their paths
In a repository other sessions touch, use `git commit -- <paths>`. A bare commit also takes whatever someone else staged.

## 7. Questions never block work
Hit a decision: apply the recommended answer, mark it overridable in HELD-QUESTIONS.md, keep going. Only sending,
spending, publishing, deleting data, root and production wait for a human, and only that one step waits.

## 8. The builder never grades its own work
Every diff is reviewed by a separate agent against its task before it merges. A passing gate proves the tests pass,
not that the tests are right.

## 9. Never test a system from inside itself
A test has to be able to fail. If the result cannot come out wrong, it is not evidence.

## 10. State lives in files
Write the log and the handoff every iteration. Assume your session can end at any moment and a stranger will continue.

## 11. Heavy work goes through the queue
Builds, tests and GPU jobs are submitted as named jobs to the shared queue, never run directly.

## 12. Production needs a human path
Plan production deploys, payments, publishing and root as human approvals from the start. Never work around a refusal.
