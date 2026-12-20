---
id: 392
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 392 — the generated kinds come from the Producers

## scope

`scripts/gen_kinds.py` no longer adds `INJECTED_EVENT_KINDS`, because the `tool` Producer declares `ToolProgress`. `substrate_boundary.py` stops naming that tuple, and takes `FinalAnswer`, `ToolCall` and `ToolResult` from the session. The generated files do not change.

## prerequisites

- 381 (gives the names in the session)
- 388 (the `tool` Producer declares `ToolProgress`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `scripts/gen_kinds.py`
- `substrate_boundary.py`
- `demo_topologies.py`, which takes `model_step` and `tool_loop_topology` from the boundary

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The four files `gen_kinds.py` writes are the same, byte for byte.
- `substrate_boundary.py` keeps every other name it gives.

## artifact contract

### Files created

- none

### Files modified

- `scripts/gen_kinds.py`
- `substrate_boundary.py`

### Edits

Line numbers are those of `c8944615`.

**`scripts/gen_kinds.py`**, lines 10–13, in its docstring. Old:

```
  - every event type a Producer declares (what Producers can emit),
  - every kind a Trigger or View listens to (what can be injected: UserMessage, ...),
  - every kind a topology injects without registering it (`tool_loop.INJECTED_EVENT_KINDS`),
  - the same for a run session, and the run start written into a caller's record,
```

New:

```
  - every event type a Producer declares (what Producers can emit),
  - every kind a Trigger or View listens to (what can be injected: UserMessage, ...),
  - the same for a run session, and the run start written into a caller's record,
```

Lines 43–46. Old:

```python
    from substrate_boundary import LEGACY_SESSION_KINDS, TURN_END_KINDS
    from substrate_boundary import INJECTED_EVENT_KINDS

    from substrate_boundary import RunSpec
```

New:

```python
    from substrate_boundary import LEGACY_SESSION_KINDS, TURN_END_KINDS

    from substrate_boundary import RunSpec
```

Lines 73–75. Old:

```python
    kinds.add(FILE_WRITTEN)
    kinds.update(t.__name__ for t in INJECTED_EVENT_KINDS)
    kinds.update(api.LIFECYCLE_KINDS)
```

New:

```python
    kinds.add(FILE_WRITTEN)
    kinds.update(api.LIFECYCLE_KINDS)
```

**`substrate_boundary.py`**, lines 55–72. Old:

```python
from topologies.session.events import FileWritten
from topologies.session.events import ModelReply
from topologies.session.events import Park
from topologies.session.events import Returned
from topologies.session.events import SessionEndRequested
from topologies.session.events import SessionWarning
from topologies.session.events import TopologyRunStarted
from topologies.session.events import UserMessage
from topologies.session.events import Attachment
from topologies.session.events import LEGACY_SESSION_KINDS
from topologies.session.events import TURN_END_KINDS
from substrate.topologies.tool_loop.events import (
    FinalAnswer,
    ToolCall,
    ToolResult,
    INJECTED_EVENT_KINDS,
)
from topologies.session.topology_definition import session_topology as _session_topology
```

New:

```python
from topologies.session.events import FileWritten
from topologies.session.events import FinalAnswer
from topologies.session.events import ModelReply
from topologies.session.events import Park
from topologies.session.events import Returned
from topologies.session.events import SessionEndRequested
from topologies.session.events import SessionWarning
from topologies.session.events import ToolCall
from topologies.session.events import ToolResult
from topologies.session.events import TopologyRunStarted
from topologies.session.events import UserMessage
from topologies.session.events import Attachment
from topologies.session.events import LEGACY_SESSION_KINDS
from topologies.session.events import TURN_END_KINDS
from topologies.session.topology_definition import session_topology as _session_topology
```

Lines 189–191, in `__all__`. Old:

```python
    "HandoffPosition",
    "INJECTED_EVENT_KINDS",
    "LANGUAGE_INTENTS",
```

New:

```python
    "HandoffPosition",
    "LANGUAGE_INTENTS",
```

### Content assertions

- `sh -c '! git grep -n "INJECTED_EVENT_KINDS" -- "*.py" "*.ts" ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `git diff --exit-code -- web/vocabulary`

### Command exit codes

- `uv run --project . ruff check scripts/gen_kinds.py substrate_boundary.py` returns 0
- `uv run --project . ruff format --check scripts/gen_kinds.py substrate_boundary.py` returns 0
- `uv run --project . python scripts/gen_kinds.py --check` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_envelope_kinds_generated_096.py tests/test_substrate_import_boundary.py tests/test_server.py tests/orchestration/session/test_kind_names.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `tests/conftest.py` runs `gen_demo_records.py` at the start of every test run, so each of these commands also runs the tool loop of `demo_topologies.py`.

## rules

- 11: the session's kinds are known in one place, the Producers of its topology.
- 16: a kind that a Producer declares is not listed a second time.

## done criteria

No Python or TypeScript of the app names `INJECTED_EVENT_KINDS`, and `gen_kinds.py --check` passes.

## notes

`substrate_boundary.py` still takes `model_step` and `tool_loop_topology` from the tool loop, for `demo_topologies.py`. That topology uses the event classes of its own modules and none of the boundary's. The group `app-imports` moves it.

`FILE_WRITTEN` and `TOPOLOGY_RUN_STARTED` stay in `gen_kinds.py` until the group `session-forms` gives them a Producer.

The rest of the docstring, and the imports inside the functions, are the work of the group `app-scripts`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
