# RUN-CURRENT
<!-- The one file every new session reads first. Exactly one run owns it at a time.
     The orchestrator updates it at start, at every iteration and at close. -->
status: ACTIVE            <!-- ACTIVE or CLOSED. A CLOSED run is never resumed. -->
run: <short name>, started <YYYY-MM-DDTHH:MM> by <who or which timer>
brief: <absolute path>/RUN-BRIEF.md
log: <absolute path>/RUN-LOG.md
held questions: <absolute path>/HELD-QUESTIONS.md
handoff: <absolute path>/HANDOFF.md
budget stop line: <for example: weekly 20%, hold new spawns at 17%>
orchestrator: tmux session <name>   <!-- how a successor checks it is alive -->
units and jobs in flight: <systemd units, queue job names>

## Rules for a session that finds this file
1. status ACTIVE and the orchestrator is alive: watch only, or leave it a message. Never start a second one.
2. status ACTIVE and the orchestrator is dead: resume from the brief, the log's tail and the handoff, under the SAME
   stop line, and write the takeover into the log and here.
3. status CLOSED: start nothing from this run.

## Close
<At close: status CLOSED, plus a five-line summary: what is now true, what is left, what waits on a human.>
