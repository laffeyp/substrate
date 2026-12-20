---
id: 578
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 578 — two readers of a record are plain

*Committed in substrate-ui.*

## scope

`handoff_calls` in `topologies/session/session_records/handoff_measure.py` keeps the two settings it follows in one dict and changes a setting in one place. `current_record.py`, which has no docstring, opens with the sentence that says what it does.

## prerequisites

- 385 (leaves the imports of `handoff_measure.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/session_records/handoff_measure.py`, as card 385 leaves it
- `topologies/session/session_records/current_record.py`
- `tests/orchestration/session/test_handoff_control.py`, `tests/orchestration/command_line/test_handoff_verb.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A row keeps its keys and their order: turn, position, model, calls, tools.
- A change of a setting in a turn shows on the row of that turn.
- A change to no handoff is the default position, and a change to no driver keeps the one before.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_records/handoff_measure.py`
- `topologies/session/session_records/current_record.py`

### Edits

1. **`handoff_measure.py`**, the function. New:

```python
def _setting_changed_by(
    payload: Mapping[str, Any], settings: Mapping[str, str]
) -> dict[str, str]:
    new = payload.get("new")
    if payload.get("field") == Control.HANDOFF:
        return {"position": str(new or HANDOFF_DEFAULT)}
    if payload.get("field") == "driver":
        return {"model": str(new or settings["model"])}
    return {}


def handoff_calls(events: Iterable[Mapping[str, Any]]) -> list[dict[str, Any]]:
    settings = {"position": str(HANDOFF_DEFAULT), "model": ""}
    rows: list[dict[str, Any]] = []
    for event in events:
        kind, payload = event.get("kind"), event.get("payload") or {}
        if kind == SessionStarted.__name__:
            settings = {
                "position": str(payload.get("handoff") or HANDOFF_DEFAULT),
                "model": str(payload.get("driver_model") or ""),
            }
        elif kind == SessionChanged.__name__:
            changed = _setting_changed_by(payload, settings)
            settings.update(changed)
            if rows:
                rows[-1].update(changed)
        elif kind == UserMessage.__name__:
            turn = int(payload.get("turn_index", len(rows)))
            rows.append({"turn": turn, **settings, "calls": 0, "tools": []})
        elif kind == ToolCall.__name__ and rows and payload.get("tool") in HANDOFF_TOOLS:
            rows[-1]["calls"] += 1
            rows[-1]["tools"].append(str(payload["tool"]))
    return rows
```

2. Its docstring. Old:

```python
"""The handoff control's measure: per turn of a session record, how many times the model handed work
to a topology."""
```

New:

```python
"""The handoff measure: for each turn of a session, how often the model handed work on."""
```

3. **`current_record.py`**, below its two license lines. Old:

```python
from __future__ import annotations

from pathlib import Path
from substrate import current_record_root
```

New:

```python
"""The record of the run a Producer is in, for a body that reads what its session has written."""

from __future__ import annotations

from pathlib import Path

from substrate import current_record_root
```

4. `uv run --project . ruff format` on the two files.

### Content assertions

- `uv run --project . python -c 'import ast; from pathlib import Path; assert ast.get_docstring(ast.parse(Path("topologies/session/session_records/current_record.py").read_text()))'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_records/handoff_measure.py topologies/session/session_records/current_record.py` returns 0
- `uv run --project . ruff format --check topologies/session/session_records/handoff_measure.py topologies/session/session_records/current_record.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806 topologies/session/session_records/handoff_measure.py topologies/session/session_records/current_record.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_records/handoff_measure.py topologies/session/session_records/current_record.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_handoff_control.py tests/orchestration/command_line/test_handoff_verb.py tests/orchestration/session/test_session_producers.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_handoff_control.py` counts the calls of turns with and without a change of the control.

## rules

- 8: every module opens with one sentence.
- 14: what an event changes is worked out in one function, and the loop puts it where it belongs.

## done criteria

Both modules meet the standard, and no code of it is broken in `session_records/`.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
