---
id: 241
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 241 — substrate-ui's kind-name and Trigger-name tests read the Topology

## scope

In `../substrate-ui`, `tests/orchestration/session/test_kind_names.py` and `tests/orchestration/session/test_trigger_names.py` read event types and Trigger ids from the session's Topology. Neither calls `to_registration()`.

## prerequisites

- 131 (creates `topology/topology.py`)
- 237 (installs the substrate of this pass in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 240. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/topology/topology.py`
- `tests/orchestration/session/test_kind_names.py`
- `tests/orchestration/session/test_trigger_names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/session/test_kind_names.py`
- `../substrate-ui/tests/orchestration/session/test_trigger_names.py`

### Edits

**`../substrate-ui/tests/orchestration/session/test_kind_names.py`**, lines 16–23. Old:

```python
from substrate.topologies.tool_loop.events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolResult,
)
```

New:

```python
from substrate.topologies.tool_loop.events import (
    FINAL_ANSWER,
    TOOL_CALL,
    TOOL_RESULT,
    FinalAnswer,
    ToolCall,
    ToolProgress,
    ToolResult,
)
```

**`../substrate-ui/tests/orchestration/session/test_kind_names.py`**, lines 43–57 before the edit above, the end of the file. Old:

```python
            registration = session_topology(
                driver=DeterministicResponder(0),
                driver_name="deterministic",
                driver_context_tokens=32768,
                seed="",
                tools={},
                session_id="s_kinds",
                workspace_path="/none",
                bundle="session",
                language=True,
                run=run,
            ).to_registration()
        written = {kind for kind in registration.producer_kinds.values() for kind in kind.schemas}
        assert written - s.SESSION_KINDS == {ToolCall.__name__, ToolResult.__name__}
        assert "ToolProgress" in registration.external_kinds
```

New:

```python
            session = session_topology(
                driver=DeterministicResponder(0),
                driver_name="deterministic",
                driver_context_tokens=32768,
                seed="",
                tools={},
                session_id="s_kinds",
                workspace_path="/none",
                bundle="session",
                language=True,
                run=run,
            )
        written = {
            event_type.__name__ for producer in session.producers for event_type in producer.emits
        }
        assert written - s.SESSION_KINDS == {ToolCall.__name__, ToolResult.__name__}
        assert ToolProgress in session.external
```

**`../substrate-ui/tests/orchestration/session/test_trigger_names.py`**, line 38. Old:

```python
    return [t.id for t in topo.to_registration().triggers]
```

New:

```python
    return [trigger.id for trigger in topo.triggers]
```

### Content assertions

- `sh -c '! grep -niE "registration" tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_trigger_names.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_trigger_names.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_trigger_names.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_trigger_names.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_kind_names.py tests/orchestration/session/test_trigger_names.py
git commit -m "pass 3, card 241: the name tests read the Topology"
```

## observation contract

None; the card changes no behavior.

## rules

- 16: an outside event is compared as the type it is.
- 21: the tests read the Topology that the session gives its caller.

## done criteria

Both files pass and call no `to_registration()`.

## notes

`external` is deprecated. The session declares its outside events there until pass 5 makes them an input Producer, and this test follows it then.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
