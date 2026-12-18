---
id: 028
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 028 — the Runtime sends an outside event as an ExternalEmission

## scope

In `runtime/execution.py`, a resume event and an injected event reach the Bus as an `ExternalEmission` with the canonical form already computed. The four parameters that take an application's event are `object`. `_kernel_error`, which nothing reads, goes.

## prerequisites

- 019 (adds `ExternalEmission`)
- 021 (drops the other write to `_kernel_error`)
- 026 (changes `runtime/execution.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2 and §7
- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/external_event.py`
- `src/substrate/runtime/payload_resolution.py`
- `tests/runtime/test_external_event.py`
- `tests/runtime/test_inject_event.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same frame for an event given on resume, injected or appended at rest.
- `inject_event` checks the event before it checks that the run is live, as today.
- An injected event takes no admission credit and gives none back.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/execution.py`

### Edits

**`src/substrate/runtime/execution.py`**, the imports as card 026 leaves them. Old:

```python
from ..topology.registration import Registrable, Registration
from ..utils import describe_error
from .external_event import ExternalEvent
from .payload_resolution import Lifecycle
from .producer_supervisor import ProducerSupervisor
```

New:

```python
from ..topology.registration import Registrable, Registration
from .external_event import ExternalEvent
from .payload_resolution import ExternalEmission
from .producer_supervisor import ProducerSupervisor
```

**`src/substrate/runtime/execution.py`**, in `Runtime.__init__`. Old:

```python
        self._record_closed = False
        self._kernel_error: str | None = None
        self._last_event: Event | None = None
```

New:

```python
        self._record_closed = False
        self._last_event: Event | None = None
```

**`src/substrate/runtime/execution.py`**, the signature of `resume`. Old:

```python
    async def resume(self, topology: Registrable, *, resume_event: Any) -> RunResult:
```

New:

```python
    async def resume(self, topology: Registrable, *, resume_event: object) -> RunResult:
```

**`src/substrate/runtime/execution.py`**, the signature of `_drive`. Old:

```python
    async def _drive(self, topology: Registrable, *, resume_event: Any) -> RunResult:
```

New:

```python
    async def _drive(self, topology: Registrable, *, resume_event: object) -> RunResult:
```

**`src/substrate/runtime/execution.py`**, in `_drive`. Old:

```python
                self._phase = RunPhase.FAILED
                self._kernel_error = describe_error(exc)
                self.terminator.record_kernel_error(exc)
```

New:

```python
                self._phase = RunPhase.FAILED
                self.terminator.record_kernel_error(exc)
```

**`src/substrate/runtime/execution.py`**, the signature of `_resume_bootstrap`. Old:

```python
    def _resume_bootstrap(self, reg: Registration, resume_event: Any) -> None:
```

New:

```python
    def _resume_bootstrap(self, reg: Registration, resume_event: object) -> None:
```

**`src/substrate/runtime/execution.py`**, the end of `_resume_bootstrap`. Old:

```python
        external = ExternalEvent(resume_event, "resume")
        kind = external.kind
        payload = external.canonicalise().builtins
        self._bus.process_event(Lifecycle(kind, payload))
```

New:

```python
        external = ExternalEvent(resume_event, "resume")
        bus.process_event(ExternalEmission(external.kind, external.canonicalise()))
```

**`src/substrate/runtime/execution.py`**, `inject_event`, the end of the file. Old:

```python
    def inject_event(self, event: Any) -> None:
        external = ExternalEvent(event, "inject")
        payload = external.validate().builtins
        kind = external.kind
        bus = getattr(self, "_bus", None)
        if bus is None:
            raise RuntimeError("inject_event called before Runtime.run/.resume; no live state")
        bus.inbox.put_nowait(Lifecycle(kind, payload))
```

New:

```python
    def inject_event(self, event: object) -> None:
        external = ExternalEvent(event, "inject")
        emission = ExternalEmission(external.kind, external.validate())
        bus = getattr(self, "_bus", None)
        if bus is None:
            raise RuntimeError("inject_event called before Runtime.run/.resume; no live state")
        bus.inbox.put_nowait(emission)
```

### Content assertions

- `sh -c '! grep -n "Lifecycle\|_kernel_error =\|_kernel_error:" src/substrate/runtime/execution.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/record/test_record_integrity.py tests/record/test_blob_claim_check.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: `_kernel_error` was written in two places and read in none, so it is deleted.
- 16: an outside event carries the canonical form it was checked with, `ExternalEmission(external.kind, external.canonicalise())`, and it is not computed a second time; any value is `object`.

## done criteria

`execution.py` names no `Lifecycle`, and `ANN401` finds nothing in it.

## notes

`git grep -n "_kernel_error"` over `src`, `tests`, `research`, `scripts` and substrate-ui finds, besides the method `record_kernel_error` and one test fixture's function name, only the writes this card and card 021 remove. `describe_error` was used in this file for that write alone.

`Any` stays imported for `cancel_producer`'s public result and the frames of `_resume_envelopes`. The group `context` changes this file after this one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
