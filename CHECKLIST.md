# Before you leave agents unattended

Build these in order. Each one exists because its absence caused a real incident.

- [ ] **A usage meter read by code, with a stop line the scheduler enforces.** Not an instruction to the agent: a check
      that refuses to start work. Book uncertain spend toward stopping.
- [ ] **Runs supervised by the OS** (systemd, a job runner, or a platform equivalent), never by one interactive session.
- [ ] **One pointer file** that says what is running, where its brief and log are, and what is in flight.
- [ ] **A watchdog per pipeline with three exit states:** flowing, stalled, could not measure. "Could not check" is never
      read as "healthy".
- [ ] **Non-interactive credentials, plus an alert when they fail.** An interactive login that expires at night stalls
      everything silently.
- [ ] **A shared queue for builds and tests, with a load cap.** No agent runs heavy work directly.
- [ ] **Write claims per repository, enforced by a hook** rather than a convention.
- [ ] **A separate agent reviewing each diff before merge.** The builder never grades its own work.
- [ ] **Mandatory VERIFIED, UNKNOWN or ASSUMED labels** on every agent report.
- [ ] **Explicit-target rules for destructive commands**, and `&&` gating on commit, push and deploy.
- [ ] **A human approval path** for production, payments, publishing and root.
- [ ] **Merges per day and time to merge as the headline metrics**, not commits or agent-hours.
