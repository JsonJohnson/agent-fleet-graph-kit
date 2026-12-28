# Wilbur as the harness example

A **harness** is the program around the model: loop, tools, permissions, memory, checks and limits. The model turns text
into more text. It can ask for an action, but can't take one. A model and a harness together are an **agent**.

[Wilbur](https://github.com/JsonJohnson/wilbur) is a local agent harness for the terminal and VS Code, driven entirely
by models on your own GPU. It is open source.

The harness is made for one agent. The [graph](../graph/README.md) goes around many agents and says where the work goes
next. This page shows what a graph needs from a harness, and how Wilbur meets each point or doesn't.

Checked with Wilbur 2.81.1, commit
[`52f346b`](https://github.com/JsonJohnson/wilbur/tree/52f346b9a100e300b7056ceaf3c6bfad893d9ee7), on 27 December 2026.

## What a graph needs

| Need | Wilbur 2.81.1 | Met? |
| --- | --- | --- |
| Start without a person | `wilbur -p "..."` runs one request and ends. It approves every tool call that would ask, also without `--yes` | Yes |
| An answer a program can read | `--output-format json` gives one object with `result`, `exit_code`, `tool_calls` and `usage`. `stream-json` gives one line per step | Yes |
| A last line with the next step | It is only text, so the brief asks for it: `NEXT: verifier \| ...` or `VERDICT: PASS \| ...` | Yes, as far as the model does it |
| Exit codes | 0 answered, 1 error, 2 bad setup, 3 turn limit (JSON forms only), 130 interrupted ([`headless.py`](https://github.com/JsonJohnson/wilbur/blob/52f346b/wilbur/headless.py)) | Yes. 0 means "answered", not "right" |
| A log | One JSON line per event. `WILBUR_EVENT_LOG` sets the file. Texts are replaced by their length ([`eventlog.py`](https://github.com/JsonJohnson/wilbur/blob/52f346b/wilbur/eventlog.py)) | Yes. With `-p` the field `session_id` was empty |
| A separate folder | `-C DIR` sets the folder it starts in. The graph makes that folder, for example a git worktree | Partly. It is a start folder, not a closed room |
| A time limit | There is no option for it with `-p`. There is a limit of 60 rounds by default | No. Put `timeout` in front |
| A role, such as builder or verifier | There is no option. Instructions come from `WILBUR.md` | No. Put the role in front of the brief |
| Guardrails that are asked before each action | There are no hooks. Wilbur has its own checks: it refused `git reset --hard` in the trial ([`gitguard.py`](https://github.com/JsonJohnson/wilbur/blob/52f346b/wilbur/tools/gitguard.py)) | No. Only its own checks |
| A sandbox | Commands run with a memory limit ([`contained.py`](https://github.com/JsonJohnson/wilbur/blob/52f346b/wilbur/tools/contained.py)). There is no closed room | No |

A verifier must not change the work. No option of Wilbur keeps it to that. Give it a throw-away copy, and compare the copy
afterwards.

## Try it without a model

Wilbur has a fake backend for tests. It plays back answers from a file, so this needs no GPU and no model. You need
Linux, Python 3.10 or newer with `venv`, and git. Start in an empty folder.

Install this exact version:

```sh
python3 -m venv wilbur-env
wilbur-env/bin/pip install "git+https://github.com/JsonJohnson/wilbur.git@52f346b9a100e300b7056ceaf3c6bfad893d9ee7"
mkdir work
```

Write the two answers that the fake model gives. The first asks for a tool, the second ends the task:

```sh
cat > script.json <<'END'
[
  {"content": "I write the file.",
   "tool_calls": [{"name": "write_file",
                   "arguments": {"path": "hello.txt", "content": "hello\n"}}]},
  "The file is there.\nNEXT: verifier | hello.txt"
]
END
```

Run it the way a graph would: with a time limit, a folder, a log and an answer in JSON:

```sh
WILBUR_EVENT_LOG="$PWD/events.jsonl" timeout 45m wilbur-env/bin/wilbur \
  -p "Write hello.txt" -C work --yes --output-format json \
  --backend fake --fake-script script.json > result.json
echo "exit $?"
```

It prints a warning that no model is running, then `exit 0`. Read the next step from the answer:

```sh
python3 -c 'import json; print(json.load(open("result.json"))["result"].splitlines()[-1])'
```

```text
NEXT: verifier | hello.txt
```

The file is in `work/hello.txt`, the steps are in `events.jsonl`. This shows that the pieces fit together. It says nothing
about how well a model works, because no model ran.

The verifier is the same command with another brief and a copy of the folder. Its last line is `VERDICT: PASS`,
`VERDICT: FAIL` or `VERDICT: UNKNOWN`.

## Planned, not there

- A small adapter, so that the graph starts Wilbur and reads its answer and its log by itself.
- A door from the sandbox to a model on the same machine.
- One real piece of work with a local model as builder and as verifier, written up as it came out.

The [roadmap](../../ROADMAP.md) has the rest. More about the parts of a harness:
[Harness engineering](https://jsonj.net/writing/harness-engineering/).
