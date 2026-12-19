#!/usr/bin/env python3
"""claim_guard.py: a pre-tool-use hook. Reads the tool call as JSON on stdin; if it would write inside a directory
whose SESSION-CLAIM.md belongs to another live session, it blocks the call (exit 2, reason on stderr) and tells the
agent to leave a note in that project's HANDOFF-INBOX.md instead. Wire it to your agent's pre-tool-use hook for the
file-writing tools and for shell commands."""
import json, os, pathlib, re, sys, time

WRITE_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
MUTATING = re.compile(r"\b(rm|mv|cp|sed -i|git (commit|push|reset|checkout|merge|rebase)|tee|truncate)\b|>>?")

def claim_for(path: pathlib.Path):
    for d in [path, *path.parents]:
        f = d / "SESSION-CLAIM.md"
        if f.is_file():
            fields = dict(l.split(": ", 1) for l in f.read_text().splitlines() if ": " in l)
            if int(fields.get("expires_epoch", "0")) > time.time():
                return d, fields
    return None, None

def main() -> int:
    call = json.load(sys.stdin)
    tool, args = call.get("tool_name", ""), call.get("tool_input", {})
    me = os.environ.get("AGENT_SESSION_ID", "")
    if tool in WRITE_TOOLS:
        target = pathlib.Path(args.get("file_path", ".")).resolve()
    elif tool == "Bash" and MUTATING.search(args.get("command", "")):
        target = pathlib.Path(call.get("cwd", ".")).resolve()
    else:
        return 0
    d, fields = claim_for(target if target.is_dir() else target.parent)
    if d and fields.get("session") != me:
        print(f"BLOCKED: {d} is claimed by session {fields.get('session')} ({fields.get('scope', '')}). "
              f"Do not edit it. Append a note to {d}/HANDOFF-INBOX.md and return to your own work.", file=sys.stderr)
        return 2
    return 0

if __name__ == "__main__":
    sys.exit(main())
