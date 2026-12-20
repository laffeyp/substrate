---
id: 939
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 939 — the check of a changed prompt names its steps

*Committed in substrate-ui.*

## scope

`harness/shakeout/prompt_after_change.py` answers its question in named functions, one for each step, in place of one loop of 39 lines with one-letter names. Its description tells no history. It prints the same line.

## prerequisites

- 419 (reads the record with `substrate.read_record`)
- 876

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `WORKING_AGREEMENT.md`, "Comments"
- `harness/shakeout/prompt_after_change.py`, as card 419 leaves it
- `harness/shakeout/controls_mid_session.ts`, `deliveries`, which runs the script and reads its line

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The script takes one record folder and prints one JSON line with the same seven fields, in the same order, for each `SessionChanged`.
- `controls_mid_session.ts` runs it under substrate's environment, from its path; it needs nothing of substrate-ui.

## artifact contract

### Files created

- none

### Files modified

- `harness/shakeout/prompt_after_change.py`

### Edits

The whole file below its two license lines. New:

```python
"""Print, for each SessionChanged in a session record, whether the next prompt carries its text.

One JSON line goes to standard output: [{"field", "old", "new", "message", "written",
"new_text_in_prompt", "old_text_in_prompt"}]. `message` is the last user message before the change.
`written` counts the non-empty fragments the change wrote: those whose generation lies from that
message's seq up to the next message's. `new_text_in_prompt` says that each of them stands in the
first PromptComposed after the change. `old_text_in_prompt` says that a non-empty fragment of the
same source, written before the change, still stands in it.

    python harness/shakeout/prompt_after_change.py <record folder>
"""

from __future__ import annotations

import json
import sys
from collections.abc import Iterable
from typing import Any

from substrate import read_record

type Envelope = dict[str, Any]


def of_kind(events: Iterable[Envelope], kind: str) -> list[Envelope]:
    return [event for event in events if event["kind"] == kind]


def composed_text(prompt: Envelope) -> str:
    payload = prompt.get("payload") or {}
    return f"{payload.get('system') or ''}\n{payload.get('text') or ''}"


def written_between(fragments: list[Envelope], first: int, end: float) -> list[Envelope]:
    written = []
    for fragment in fragments:
        generation = (fragment["payload"].get("provenance") or {}).get("generation")
        if isinstance(generation, int) and first <= generation < end:
            written.append(fragment["payload"])
    return written


def replaced_texts(earlier: list[Envelope], written: list[Envelope]) -> list[str]:
    sources = {fragment["source"] for fragment in written}
    kept = {fragment["text"] for fragment in written} | {""}
    payloads = [fragment["payload"] for fragment in earlier]
    return [
        payload["text"]
        for payload in payloads
        if payload["source"] in sources and payload["text"] not in kept
    ]


def delivery(events: list[Envelope], position: int) -> Envelope:
    earlier, later = events[:position], events[position:]
    message = of_kind(earlier, "UserMessage")[-1]
    end = next((event["seq"] for event in of_kind(later, "UserMessage")), float("inf"))
    written = written_between(of_kind(events, "PromptFragment"), message["seq"], end)
    prompt = next(iter(of_kind(later, "PromptComposed")), None)
    text = composed_text(prompt or {})
    texts = [fragment["text"] for fragment in written if fragment["text"]]
    change = events[position]["payload"]
    return {
        "field": change["field"],
        "old": change["old"],
        "new": change["new"],
        "message": message["payload"].get("text", ""),
        "written": len(texts),
        "new_text_in_prompt": prompt is not None and all(new in text for new in texts),
        "old_text_in_prompt": any(
            old in text for old in replaced_texts(of_kind(earlier, "PromptFragment"), written)
        ),
    }


def deliveries(events: list[Envelope]) -> list[Envelope]:
    return [
        delivery(events, position)
        for position, event in enumerate(events)
        if event["kind"] == "SessionChanged"
    ]


if __name__ == "__main__":
    print(json.dumps(deliveries(list(read_record(sys.argv[1], resolve_blobs=True)))))
```

### Content assertions

- `sh -c '! grep -nE "sys\.path|sprint|K299|§" harness/shakeout/prompt_after_change.py'`
- Before the commit, the old script and the new one print the same line for a record in which a change is delivered, one is not, and one has no prompt after it:

```
uv run --project . python -c '
import contextlib, io, json, runpy, subprocess, sys, tempfile
from pathlib import Path
from unittest.mock import patch
name = "harness/shakeout/prompt_after_change.py"
old = Path(tempfile.mkdtemp()) / "old.py"
old.write_text(subprocess.run(["git", "show", f"HEAD:{name}"], capture_output=True, text=True, check=True).stdout)
def event(seq, kind, **payload):
    return {"seq": seq, "kind": kind, "payload": payload}
def fragment(seq, source, text, generation):
    return event(seq, "PromptFragment", source=source, text=text, provenance={"generation": generation})
change = {"field": "guidance", "old": "a", "new": "b"}
events = [
    event(0, "UserMessage", text="first"), fragment(1, "bundle", "old words", 0), event(2, "PromptComposed", system="old words", text="first"),
    event(3, "UserMessage", text="second"), event(4, "SessionChanged", **change), fragment(5, "bundle", "new words", 3), fragment(6, "role", "", 3),
    event(7, "PromptComposed", system="new words", text="second"), event(8, "UserMessage", text="third"), event(9, "SessionChanged", **change),
    fragment(10, "bundle", "last words", 8), event(11, "PromptComposed", system="new words", text=None), event(12, "SessionChanged", **change),
]
def printed(script):
    out = io.StringIO()
    with patch("substrate.read_record", lambda root, resolve_blobs: iter(events)), patch.object(sys, "argv", [script, "x"]), contextlib.redirect_stdout(out):
        runpy.run_path(script, run_name="__main__")
    return out.getvalue()
was = printed(str(old))
assert was == printed(name), (was, printed(name))
assert [(d["new_text_in_prompt"], d["old_text_in_prompt"]) for d in json.loads(was)] == [(True, False), (False, True), (False, False)], was
'
```

### Command exit codes

Each returns 0:

- `uv run --project . ruff check harness/shakeout/prompt_after_change.py`
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,C901 harness/shakeout/prompt_after_change.py`
- `uv run --project . ruff format --check harness/shakeout/prompt_after_change.py`
- `uv run --project . python ../substrate/scripts/strip_comments.py --check harness/shakeout/prompt_after_change.py`
- `uv run --project . python scripts/checks/check_names.py`
- `npm run typecheck`
- `uv run --project . python scripts/checks/check_gate_index.py`

## observation contract

For the close of the pass: `npx tsx harness/run_gates.ts --names controls_mid_session`. It reads the script's line after each change it makes, prints its line `ok` as before and exits 0.

## rules

- 8: the description says what is printed, with no sprint and no section mark; the usage stands below its first line.
- 14: each function does one step, and `delivery` puts them together.
- 17: the names say what each value is.

## done criteria

The script prints what it printed, and each step of the answer has a name.

## notes

The line that put the repository on `sys.path` goes, because card 419 left nothing for it to find. A record that holds a change before any user message still stops the script, now with `IndexError` where it was `StopIteration`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract names the runs for the close.
- [x] One file, one concept.
