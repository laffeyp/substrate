---
id: 097
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 097 — Firing builds one Ctx for each Trigger

## scope

The Bus gives `Firing.evaluate` the event, the Views and the staged messages. `Firing` builds one `Ctx` for each Trigger it evaluates and uses it for the Predicate and for the input.

## prerequisites

- 024, 030 (of `events`; leave `trigger_firing.py` and `bus.py` as quoted)
- 091 (gives `Ctx` its constructor)
- 096 (adds `TriggerReg.on`, and lets a registered Predicate and input take a `Ctx`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §4
- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/bus/bus.py`
- `src/substrate/trigger/context.py`
- `src/substrate/topology/registration.py`

## signal contract

### Emits

- none — behavior-preserving; the frames are those of today

### Consumes

- the files under `context_files`

### Invariants

- The same Triggers fire on the same events with the same inputs.
- The time a Predicate is measured by starts just before the Predicate is called, and holds the decoding of the payload and of the Views it reads, as today.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/trigger_firing.py`
- `src/substrate/bus/bus.py`

### Edits

**`src/substrate/runtime/trigger_firing.py`**, line 8. Old:

```python
from collections.abc import Callable, Sequence
```

New:

```python
from collections.abc import Callable, Mapping, Sequence
```

**`src/substrate/runtime/trigger_firing.py`**, in the imports as card 024 leaves them. Old:

```python
from ..trigger import Logical
from ..trigger.context import TriggerContext
from ..utils import describe_error
```

New:

```python
from ..trigger import Ctx, Logical
from ..utils import describe_error
```

**`src/substrate/runtime/trigger_firing.py`**, the imports under `TYPE_CHECKING`. Old:

```python
    from ..record.sidecar import DiagnosticSidecar
    from ..topology.registration import TriggerReg
```

New:

```python
    from ..record.sidecar import DiagnosticSidecar
    from ..topology.registration import TriggerReg
    from ..view.definition import ViewShape
```

**`src/substrate/runtime/trigger_firing.py`**, the start of `evaluate`. Old:

```python
    def evaluate(self, event: Event, context: TriggerContext) -> None:
        triggers = self._triggers
        for index in self._trigger_index.select(event):
            if index in self._quarantined:
                continue
            trigger = triggers[index]
            self._trigger_match_count[index] = self._trigger_match_count.get(index, 0) + 1
            started_at = time.perf_counter()
```

New:

```python
    def evaluate(
        self,
        event: Event,
        views: Mapping[str, ViewShape],
        staged: Mapping[str, Any],
    ) -> None:
        triggers = self._triggers
        for index in self._trigger_index.select(event):
            if index in self._quarantined:
                continue
            trigger = triggers[index]
            self._trigger_match_count[index] = self._trigger_match_count.get(index, 0) + 1
            context: Ctx[Any] = Ctx(event, trigger.on, views, staged)
            started_at = time.perf_counter()
```

**`src/substrate/bus/bus.py`**, lines 7–11. Old:

```python
import asyncio
import time
from collections import deque
from types import MappingProxyType
from typing import TYPE_CHECKING, Any
```

New:

```python
import asyncio
import time
from collections import deque
from typing import TYPE_CHECKING, Any
```

**`src/substrate/bus/bus.py`**, in the imports as card 030 leaves them. Old:

```python
from ..runtime.trigger_firing import Firing
from ..trigger.context import TriggerContext
from ..utils import describe_error
```

New:

```python
from ..runtime.trigger_firing import Firing
from ..utils import describe_error
```

**`src/substrate/bus/bus.py`**, `evaluate_triggers`. Old:

```python
    def evaluate_triggers(self, event: Event) -> None:
        context = TriggerContext(
            event=event,
            views=MappingProxyType(self._reg.views),
            staged=MappingProxyType(self.staged),
        )
        self._firing.evaluate(event, context)
```

New:

```python
    def evaluate_triggers(self, event: Event) -> None:
        self._firing.evaluate(event, self._reg.views, self.staged)
```

### Content assertions

- `sh -c '! grep -n "TriggerContext\|MappingProxyType" src/substrate/runtime/trigger_firing.py src/substrate/bus/bus.py'`
- `sh -c 'test "$(grep -c "Ctx(event, trigger.on, views, staged)" src/substrate/runtime/trigger_firing.py)" = 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/trigger_firing.py src/substrate/bus/bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/trigger_firing.py src/substrate/bus/bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/trigger_firing.py src/substrate/bus/bus.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime tests/route tests/topology tests/record/test_sidecar.py tests/conformance/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: a Trigger's context is built in one place, the part that evaluates it.
- 16: the Bus passes the three values it has and no longer wraps them in a second context.

## done criteria

Neither file names `TriggerContext`, and one `Ctx` serves a Trigger's Predicate and its input.

## notes

The body of `evaluate` already calls the Predicate and the input builder with a local named `context`, so those two lines do not change. The rest of the function stays as it is: pass 3 takes `Firing`.

`context` states its type because `TriggerReg.on` is a bare `type`: a registration holds Triggers of many event types, so `mypy` has none to infer.

Building a `Ctx` stores four references and decodes nothing. It was done inside the measured time and is now done before it, so the measure loses only that. The decoding stays in `c.event` and `c[view]`, inside the Predicate's call.

The read-only wrappers guarded the mappings while a Predicate could reach `context.views`. A `Ctx` keeps its Views and staged messages to itself and types them as `Mapping`, so nothing outside the Bus can write to them. `Any` is still used in both files, for the tuple of a scheduled Producer, which pass 3 changes. Both files are finished here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
