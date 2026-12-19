---
id: 159
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 159 — the old Bus and the old terminator state what they read of a run

## scope

`bus/bus.py` and `runtime/run_terminator.py` each get a `Protocol` that states the members of the run they read and write, and take the run by that type. Neither names the class `Runtime` any more, so card 136 can replace that class by itself.

## prerequisites

- none; it is built after card 133 and before card 134

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/bus/bus.py`
- `src/substrate/runtime/run_terminator.py`
- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/producer_supervisor.py`
- `src/substrate/record/sidecar.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No statement that runs changes in either file.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/bus/bus.py`
- `src/substrate/runtime/run_terminator.py`

### Edits

**`src/substrate/bus/bus.py`**, line 10. Old:

```python
from typing import TYPE_CHECKING, Any
```

New:

```python
from typing import TYPE_CHECKING, Any, Protocol
```

**`src/substrate/bus/bus.py`**, lines 43–49. Old:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..runtime.execution import Runtime
    from ..topology.registration import Registration


_STUCK_QUIESCENT_POLLS = 2
```

New:

```python
if TYPE_CHECKING:
    from ..record.record_writer import RecordWriter
    from ..record.sidecar import WriterStatsSidecar
    from ..topology.registration import Registration


_STUCK_QUIESCENT_POLLS = 2


class _RunEnd(Protocol):
    def consult(self, event: Event | None, *, quiescent: bool) -> None: ...

    def fail_stuck_quiescent(self) -> None: ...


class _RunState(Protocol):
    _phase: RunPhase
    _last_event: Event | None
    _final_event: Event | None

    @property
    def _stats(self) -> WriterStatsSidecar | None: ...

    @property
    def terminator(self) -> _RunEnd: ...

    def _flush_scheduled(self) -> None: ...
```

**`src/substrate/bus/bus.py`**, line 63, in `Bus.__init__`. Old:

```python
        runtime: Runtime,
```

New:

```python
        runtime: _RunState,
```

**`src/substrate/runtime/run_terminator.py`**, line 7. Old:

```python
from typing import TYPE_CHECKING, Any
```

New:

```python
from typing import TYPE_CHECKING, Any, Protocol
```

**`src/substrate/runtime/run_terminator.py`**, lines 20–25. Old:

```python
if TYPE_CHECKING:
    from .execution import Runtime


class RunTerminator:
    def __init__(self, runtime: Runtime, termination: TerminationPolicy) -> None:
```

New:

```python
if TYPE_CHECKING:
    from ..bus import Bus
    from ..record.record_writer import RecordWriter
    from .producer_supervisor import ProducerSupervisor


class _RunState(Protocol):
    _phase: RunPhase

    @property
    def _bus(self) -> Bus: ...

    @property
    def _record(self) -> RecordWriter: ...

    @property
    def _supervisor(self) -> ProducerSupervisor: ...

    @property
    def _established(self) -> bool: ...

    @property
    def _record_closed(self) -> bool: ...


class RunTerminator:
    def __init__(self, runtime: _RunState, termination: TerminationPolicy) -> None:
```

### Content assertions

- `sh -c '! grep -nE "import Runtime|: Runtime" src/substrate/bus/bus.py src/substrate/runtime/run_terminator.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/bus/bus.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/bus/bus.py src/substrate/runtime/run_terminator.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_runtime.py tests/runtime/test_failure_frames.py tests/test_structure.py` returns 0

## observation contract

None; the card changes only types.

## rules

- 11: each module states the whole of what it knows of the run.
- 13: a `Protocol` is the plain Python form of an interface that something else provides.

## done criteria

The class `Runtime` can be replaced without a change to either module.

## notes

Both Protocols live until their modules go: `run_terminator.py` in card 161, the old `Bus` in card 137. They name private members because the two modules read them today; that is what the new modules end. `SLF001` is off until card 157.

A small file typed for the purpose, with these two Protocols and the real `Runtime` assigned to each, passes `mypy --strict`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
