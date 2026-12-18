---
id: 103
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 103 — the Runtime builds RunStarted from the Topology's description

## scope

The `Registrable` Protocol gains `describe`. In `runtime/execution.py` one method, `_build_run_started`, builds `RunStarted` for a fresh run and for a resumed one, from the description, the baseline and the Runtime's own settings. Nothing calls `run_manifest` any more.

## prerequisites

- 028 (of `events`; leaves `runtime/execution.py` as quoted)
- 098 (leaves `topology/registration.py` as quoted)
- 102 (gives `Topology.describe`)
- 110 (makes `testing_support/runtime_faults.py`, which replaces `Runtime._resume_bootstrap`, pass on any arguments)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §5
- `src/substrate/topology/registration.py`
- `src/substrate/topology/definition.py`
- `src/substrate/runtime/execution.py`
- `src/substrate/runtime/run_manifest.py`
- `src/substrate/runtime/run_start.py`
- `src/substrate/event/lifecycle.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same `RunStarted` payload for a fresh run and for one that follows a finalised run.
- The description is built when the run opens, so `substrate validate` does no more work than today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/registration.py`
- `src/substrate/runtime/execution.py`

### Edits

**`src/substrate/topology/registration.py`**, line 13. Old:

```python
from ..event import Subscription
```

New:

```python
from ..event import Subscription
from ..event.lifecycle import TopologyManifest
```

**`src/substrate/topology/registration.py`**, the end of the file. Old:

```python
class Registrable(Protocol):
    def to_registration(self) -> Registration: ...
```

New:

```python
class Registrable(Protocol):
    def to_registration(self) -> Registration: ...

    def describe(self, registration: Registration) -> TopologyManifest: ...
```

**`src/substrate/runtime/execution.py`**, the imports as card 028 leaves them. Old:

```python
from ulid import ULID

from ..bus import Bus
from ..event import Event
from ..exceptions import FsyncError, RegistrationError
```

New:

```python
from msgspec import UNSET
from ulid import ULID

from ..bus import Bus
from ..event import Event
from ..event.kinds import VOCAB_VERSION
from ..event.lifecycle import RunStarted
from ..exceptions import FsyncError, RegistrationError
```

**`src/substrate/runtime/execution.py`**, later in the imports. Old:

```python
from .producer_supervisor import ProducerSupervisor
from .run_manifest import run_manifest
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus
```

New:

```python
from .producer_supervisor import ProducerSupervisor
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus
```

**`src/substrate/runtime/execution.py`**, in `Runtime.__init__`. Old:

```python
        self._run_id: str = ""
        self._replay_ceiling: str = "3a"
```

New:

```python
        self._run_id: str = ""
        self._run_name: str | None = None
        self._replay_ceiling: str = "3a"
```

**`src/substrate/runtime/execution.py`**, in `_drive`. Old:

```python
            if resuming:
                self._resume_bootstrap(reg, resume_event)
            else:
                self._bootstrap(reg)
```

New:

```python
            if resuming:
                self._resume_bootstrap(topology, reg, resume_event)
            else:
                self._bootstrap(topology, reg)
```

**`src/substrate/runtime/execution.py`**, `_bootstrap` as card 026 leaves it. Old:

```python
    def _bootstrap(self, reg: Registration) -> None:
        opening = run_manifest(
            reg,
            run_id=self._run_id,
            name=getattr(self, "_run_name", None),
            termination_name=self._termination.name,
            fsync=self._fsync,
            admission=self._admission_bound,
            budget_us=self._budget_us,
            hysteresis_k=self._hysteresis_k,
            replay_ceiling=self._replay_ceiling,
        )
        for frame in opening_frames(self._record, opening, reg.initials):
```

New:

```python
    def _build_run_started(
        self,
        topology: Registrable,
        reg: Registration,
        *,
        name: str | None,
        previous_run_id: str | None = None,
    ) -> RunStarted:
        return RunStarted(
            run_id=self._run_id,
            name=name if name is not None else UNSET,
            previous_run_id=previous_run_id if previous_run_id is not None else UNSET,
            topology=topology.describe(reg),
            baseline=reg.baseline,
            config={
                "fsync": type(self._fsync).__name__,
                "admission": self._admission_bound,
                "budget_us": self._budget_us,
                "hysteresis_k": self._hysteresis_k,
                "replay_ceiling": self._replay_ceiling,
                "vocab_version": VOCAB_VERSION,
            },
        )

    def _bootstrap(self, topology: Registrable, reg: Registration) -> None:
        opening = self._build_run_started(topology, reg, name=self._run_name)
        for frame in opening_frames(self._record, opening, reg.initials):
```

**`src/substrate/runtime/execution.py`**, the start of `_resume_bootstrap` as cards 025 and 028 leave it. Old:

```python
    def _resume_bootstrap(self, reg: Registration, resume_event: object) -> None:
        bus = self._bus
        restored = restore_run(self._resume_envelopes)
        fold_views(self._resume_envelopes, reg.views)
        bus.next_seq = restored.next_seq
        if restored.finalised:
            opening = run_manifest(
                reg,
                run_id=self._run_id,
                name=restored.name,
                termination_name=self._termination.name,
                fsync=self._fsync,
                admission=self._admission_bound,
                budget_us=self._budget_us,
                hysteresis_k=self._hysteresis_k,
                replay_ceiling=self._replay_ceiling,
                previous_run_id=restored.run_id,
            )
            bus.process_event(opening)
```

New:

```python
    def _resume_bootstrap(
        self, topology: Registrable, reg: Registration, resume_event: object
    ) -> None:
        bus = self._bus
        restored = restore_run(self._resume_envelopes)
        fold_views(self._resume_envelopes, reg.views)
        bus.next_seq = restored.next_seq
        if restored.finalised:
            opening = self._build_run_started(
                topology, reg, name=restored.name, previous_run_id=restored.run_id
            )
            bus.process_event(opening)
```

### Content assertions

- `sh -c '! grep -n "run_manifest" src/substrate/runtime/execution.py'`
- `sh -c 'test "$(git grep -c "RunStarted($" -- src/substrate/runtime/execution.py | cut -d: -f2)" = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/registration.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/topology/registration.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/registration.py src/substrate/runtime/execution.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/topology tests/producer tests/cli/test_command_line.py tests/cli/test_failure_surfacing.py tests/record/test_topology_manifest.py tests/record/test_runs_on_a_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the Runtime asks the Topology for its description, `topology=topology.describe(reg)`, and knows nothing of its parts.
- 12: the two copies of the eleven-argument call are one method, `_build_run_started`.
- 15: `_run_name` is set in `__init__`, so the `getattr` with a default is gone.

## done criteria

A run's `RunStarted` is built in one place, from the Topology's own description, and the twelve records match.

## notes

`config` stays a plain dict: form §2 keeps it one. `Runtime._termination.name` was passed in for the policy's name; `Topology.describe` reads the same policy, the one `to_registration` registers.

`describe` runs where `run_manifest` ran, inside the `try` of `_drive`, so an error in it is recorded as a kernel error, as before.

`Topology` is the only class in the two repositories that a Runtime is given. The class `_DeadReference` in `tests/cli/test_command_line.py` has `to_registration` only; `substrate validate` calls nothing else.

`Any` stays imported in `execution.py` for `cancel_producer`'s public result and the frames of `_resume_envelopes`. Both files are finished here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
