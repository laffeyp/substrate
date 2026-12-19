---
id: 216
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 216 — the refusal tests ask the Topology

## scope

`tests/runtime/test_robustness_failures.py` asks `topology.validate()` to refuse a View that listens to nothing, and `tests/runtime/test_runtime_liveness.py` asks `topology.bodies_for_run()` to refuse a factory that raises. Neither file names the `Registration`, its module or `runtime/run_result.py`.

## prerequisites

- 069 (puts `Budget` and `Cap` in `producer/producer.py`)
- 126 (puts `RunPhase` and `RunStatus` in `bus/phase.py`)
- 132 (gives the Topology the two methods)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `src/substrate/bus/phase.py`
- `tests/runtime/test_robustness_failures.py`
- `tests/runtime/test_runtime_liveness.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Each refusal is a `RegistrationError` with the text it had.

## artifact contract

### Files created

- none

### Files modified

- `tests/runtime/test_robustness_failures.py`
- `tests/runtime/test_runtime_liveness.py`

### Edits

**`tests/runtime/test_robustness_failures.py`**, lines 63–64. Old:

```python
    with pytest.raises(RegistrationError, match="subscription is empty"):
        topology.to_registration()
```

New:

```python
    with pytest.raises(RegistrationError, match="subscription is empty"):
        topology.validate()
```

**`tests/runtime/test_runtime_liveness.py`**, lines 19–27. Old:

```python
from substrate.exceptions import RegistrationError
from substrate.topology.registration import Budget, Cap
from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.event.lifecycle import RunFailureReason
from substrate.runtime.run_result import RunPhase, RunStatus
```

New:

```python
from substrate.bus.phase import RunPhase, RunStatus
from substrate.exceptions import RegistrationError
from substrate.trigger import PerEvent
from substrate.termination.policy import quiescence
from substrate.topology.topology import Initial, Topology
from substrate.producer.producer import Budget, Cap, Producer
from substrate.trigger import Trigger
from substrate.event.lifecycle import RunFailureReason
```

**`tests/runtime/test_runtime_liveness.py`**, line 113. Old:

```python
def test_a_factory_that_raises_is_refused_at_registration() -> None:
```

New:

```python
def test_a_factory_that_raises_is_refused_before_the_run() -> None:
```

**`tests/runtime/test_runtime_liveness.py`**, lines 124–125. Old:

```python
    with pytest.raises(RegistrationError, match="no socket at build time"):
        topo.to_registration()
```

New:

```python
    with pytest.raises(RegistrationError, match="no socket at build time"):
        topo.bodies_for_run()
```

### Content assertions

- `sh -c '! grep -nE "to_registration|topology\.registration|run_result" tests/runtime/test_robustness_failures.py tests/runtime/test_runtime_liveness.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/runtime/test_robustness_failures.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/runtime/test_robustness_failures.py tests/runtime/test_runtime_liveness.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_robustness_failures.py tests/runtime/test_runtime_liveness.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: the test of the factory is named for when the refusal comes, now that nothing is registered.
- 21: each test asks the Topology, as a run does.

## done criteria

Both files pass and name no `Registration`.

## notes

`test_empty_view_subscription_rejected` keeps a projection of the old View form. A View of the new form that listens to nothing cannot be made, which `tests/view/test_view.py` holds, so this check goes with the old form in pass 6.

`test_one_subscription_rule` covers `Subscription.matches`, which `view_at` still uses.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
