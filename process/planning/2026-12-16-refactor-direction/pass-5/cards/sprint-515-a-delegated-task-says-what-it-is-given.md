---
id: 515
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 515 — a delegated task says what it is given

*Committed in substrate-ui.*

## scope

In `child_session_delegation/child_session.py` and `delegate_tool.py` no function takes or gives `Any`, the class of a child's failure is found in a table, and the docstring of the tool tells no history.

## prerequisites

- 408, 425, 429 (change the imports of `delegate_tool.py`)
- 447 (types the event a turn is begun with)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/child_session_delegation/child_session.py`, `delegate_tool.py`, as card 429 leaves them
- `topologies/session/turn_execution/dispatcher.py`, `TurnEventBuilder`, as card 447 leaves it
- `topologies/session/session_records/session_record.py`, `turn_replies`
- `tests/orchestration/delegation/test_delegate_arguments.py`, `test_delegate_child_session.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The tool's text, schema, caps, answers and refusals stay, and so do the four classes of a failure.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/child_session_delegation/child_session.py`
- `topologies/session/child_session_delegation/delegate_tool.py`

### Edits

1. **`topologies/session/child_session_delegation/child_session.py`**, its docstring, lines 3–5. Old:

```python
"""A delegate child: a session in the catalog that inherits its caller's settings, runs its task as
its first turn, and answers or fails in one of four classes; the caller's cancel hook interrupts
it."""
```

New:

```python
"""Runs a task in a child session, which inherits its caller's settings and answers or fails.

The child stands in the catalog like any session, the task is its first turn, and a cancel of the
caller's tool interrupts it.
"""
```

Line 13. The import goes:

```python
from typing import Any
```

Lines 47–60. Old:

```python
def _iter_record(record_root: Path) -> Any:
    return list(read_record(record_root, resolve_blobs=True))


def classify_failure(error: Any) -> str:
    if not isinstance(error, str):
        return "error"
    if "no_final_answer" in error:
        return "no_answer"
    if "session_create_failed" in error:
        return "create_failed"
    if "turn_failed" in error:
        return "turn_failed"
    return "error"
```

New:

```python
_FAILURE_CLASSES = {
    "no_final_answer": "no_answer",
    "session_create_failed": "create_failed",
    "turn_failed": "turn_failed",
}


def classify_failure(error: str | None) -> str:
    said = error or ""
    return next((name for mark, name in _FAILURE_CLASSES.items() if mark in said), "error")
```

Line 113. Old:

```python
    finals = turn_replies(_iter_record(Path(record_root)))
```

New:

```python
    finals = turn_replies(read_record(Path(record_root), resolve_blobs=True))
```

2. **`topologies/session/child_session_delegation/delegate_tool.py`**, its docstring, lines 3–20. Old:

```python
"""delegate — a session hands a subtask to a child session and the answer folds back (application-
parity W2.1, research r8 § 4.6).

Every child is a session in the catalog: it has a record, a pane a person can write to, and its
caller as its parent, so ending or deleting the caller ends or deletes it. A child
runs on the model the call names, else on the caller's; in the caller's workspace; with the caller's
guidance bundle, length, tone, handoff and tool allow-list (a read-only caller makes a read-only
child). Its turn runs to the session's own step limit, and its answer is the tool's result. A call
can instead route the task to a standing session by name, or fan out to several children at once.

Before K323 the default child was a bare `tool_loop` agent capped at six steps, with no pane, and a
fan-out child with no driver ran on the deterministic stand-in.

CAPS. Depth counts the caller's ancestors in the catalog (a child that delegates is one deeper);
`max_children` bounds how many children one tool instance starts; `max_total_children` bounds the
whole tree under the topmost ancestor. At any cap the call raises, which the loop records as a
failed `ToolResult` the model reads. Interrupting the caller's turn interrupts its children's turns.
"""
```

New:

```python
"""The `delegate` tool, with which a session hands a task to another session and reads its answer.

A child is a session in the catalog, with a record, a pane a person can write to, and its caller as
its parent, so it ends and is deleted with its caller. It runs on the model the call names or else
on the caller's, in the caller's workspace, with the caller's guidance, controls and allowed tools.
A call can also name a standing session, or start several children at once.

Three caps hold: how deep children may nest, how many one tool starts, and how many sessions one
tree holds. A call past a cap raises, and the model reads that as the tool's failure. Interrupting
the caller's turn interrupts its children's.
"""
```

Line 190. Old:

```python
        def _build(_manifest: Any, record_path: Path) -> Any:
```

New:

```python
        def _build(_manifest: SessionManifest, record_path: Path) -> UserMessage:
```

Line 232. Old:

```python
        parent: SessionManifest, spec_raw: Any, timeout: float | None, ctx: ToolContext | None
```

New:

```python
        parent: SessionManifest, spec_raw: object, timeout: float | None, ctx: ToolContext | None
```

### Content assertions

- `sh -c '! grep -nE "K323|§|_iter_record|: Any[,)]|-> Any" topologies/session/child_session_delegation/child_session.py topologies/session/child_session_delegation/delegate_tool.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/child_session_delegation` returns 0
- `uv run --project . ruff format --check topologies/session/child_session_delegation` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 topologies/session/child_session_delegation/child_session.py topologies/session/child_session_delegation/delegate_tool.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/child_session_delegation/child_session.py topologies/session/child_session_delegation/delegate_tool.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/delegation tests/orchestration/session_runs/test_tools_say_what_comes_next.py tests/orchestration/test_modules_import_alone.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_delegate_child_session.py` runs children to an answer, to each failure and past each cap.

## rules

- 8: the docstring says what the tool does and what it refuses.
- 13: the mark of a failure and its class stand in a table, in the order they were asked.
- 16: the turn is begun with a `UserMessage`, and what a model sent for `children` is an `object` until it is looked at.

## done criteria

Neither module breaks one of the codes named.

## notes

The body of `make_delegate` waits for row 519 of the deck, and its entry in the complexity baseline with it. `ChildOutcome` keeps its annotation until the pass after the sixth.

`turn_replies` reads the events once, so it needs no list.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
