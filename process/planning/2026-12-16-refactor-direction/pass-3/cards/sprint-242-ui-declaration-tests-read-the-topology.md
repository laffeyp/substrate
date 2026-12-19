---
id: 242
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 242 — substrate-ui's declaration and refusal tests read the Topology

## scope

In `../substrate-ui`, `tests/orchestration/session/test_scripted_session_declaration.py` reads the driver stepper and its Trigger from the Topology and fires that Trigger through its own `when` and `input`. `tests/orchestration/session/test_session_topology_refuses_all_completed.py` reads the policy from the Topology. Neither names a `Registration`.

## prerequisites

- 066, 123 (give a Trigger `kinds`, `event_types` and `firing_policy`)
- 132 (gives the Topology `validate` and `termination_policy`)
- 237 (installs the substrate of this pass in that worktree)

## where this card runs

In `../substrate-ui`, on its branch `pass3-run2`, after card 241. `git status --short` prints nothing there before it begins. Every path and command below is from the root of `../substrate-ui`, unless it begins with `../`.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/src/substrate/topology/topology.py`
- `../substrate/src/substrate/trigger/trigger.py`
- `tests/orchestration/fixtures/session_ci_topology.py`
- `tests/orchestration/session/test_scripted_session_declaration.py`
- `tests/orchestration/session/test_session_topology_refuses_all_completed.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed, and the five cases of the fired Trigger stay.

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/tests/orchestration/session/test_scripted_session_declaration.py`
- `../substrate-ui/tests/orchestration/session/test_session_topology_refuses_all_completed.py`

### Edits

**`../substrate-ui/tests/orchestration/session/test_scripted_session_declaration.py`**, lines 3–53. Old:

```python
"""Sprint 465 — `ci_session_topology` returns a `Topology` whose registration declares the
driver stepper, its initial and the `driver-stepper-on-returned` Trigger.
"""

from __future__ import annotations

from typing import Any

from substrate import Ctx, Event, PerEvent, Registration, Topology
from support.ci_session import calculator_ci_session
from topologies.session.events import TURN_END_KINDS
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from topologies.session.session_vocabulary.kinds import SessionTriggerId

_TURNS = ("what is 2+2", "and 3+3", "/exit")


def test_ci_session_topology_is_a_declaration() -> None:
    topo = calculator_ci_session(turns=_TURNS)
    assert isinstance(topo, Topology)
    assert hasattr(topo, "to_registration")


def test_driver_stepper_pieces_are_declared() -> None:
    reg = calculator_ci_session(turns=_TURNS).to_registration()
    stepper = reg.producer_kinds[SessionProducerKind.DRIVER_STEPPER]
    assert stepper.deterministic is True
    assert set(stepper.schemas) == {"UserMessage"}
    assert [(i.kind, i.input) for i in reg.initials] == [
        ("session_prompt", {}),
        (SessionProducerKind.DRIVER_STEPPER, {"turn_index": 0}),
    ]
    (trigger,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    assert trigger.subscription.kinds == TURN_END_KINDS
    assert trigger.starts == SessionProducerKind.DRIVER_STEPPER
    assert isinstance(trigger.policy, PerEvent)
    assert reg.termination is not None
    assert reg.termination.name == "threshold_count(SessionEnded,1)"


def _fire(reg: Registration, kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    (trigger,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    event = Event(seq=1, kind=kind, schema=f"{kind}@1", producer=None, t=0.0, payload=payload)
    context = Ctx(event, trigger.on, {}, {})
    if not trigger.predicate(context):
        return False, None
    return True, trigger.input_builder(context)


def test_returned_trigger_behaves_as_the_raw_form_on_returned_and_park() -> None:
    reg = calculator_ci_session(turns=_TURNS).to_registration()
```

New:

```python
"""Sprint 465 — `ci_session_topology` returns a `Topology` that declares the driver stepper, its
initial and the `driver-stepper-on-returned` Trigger.
"""

from __future__ import annotations

from typing import Any

from substrate import Ctx, Event, PerEvent, Topology, Trigger
from support.ci_session import calculator_ci_session
from topologies.session.events import TURN_END_KINDS, UserMessage
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from topologies.session.session_vocabulary.kinds import SessionTriggerId

_TURNS = ("what is 2+2", "and 3+3", "/exit")


def _stepper_trigger(session: Topology) -> Trigger[Any, Any]:
    (trigger,) = [
        trigger
        for trigger in session.triggers
        if trigger.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED
    ]
    return trigger


def test_ci_session_topology_is_a_declaration() -> None:
    topo = calculator_ci_session(turns=_TURNS)
    assert isinstance(topo, Topology)
    topo.validate()


def test_driver_stepper_pieces_are_declared() -> None:
    session = calculator_ci_session(turns=_TURNS)
    (stepper,) = [
        producer
        for producer in session.producers
        if producer.kind == SessionProducerKind.DRIVER_STEPPER
    ]
    assert stepper.deterministic is True
    assert stepper.emits == (UserMessage,)
    assert [(initial.producer.kind, initial.input) for initial in session.initial] == [
        ("session_prompt", {}),
        (SessionProducerKind.DRIVER_STEPPER, {"turn_index": 0}),
    ]
    trigger = _stepper_trigger(session)
    assert trigger.kinds == TURN_END_KINDS
    assert trigger.start.kind == SessionProducerKind.DRIVER_STEPPER
    assert isinstance(trigger.firing_policy, PerEvent)
    assert session.termination_policy.name == "threshold_count(SessionEnded,1)"


def _fire(trigger: Trigger[Any, Any], kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    event = Event(seq=1, kind=kind, schema=f"{kind}@1", producer=None, t=0.0, payload=payload)
    context: Ctx[Any] = Ctx(event, trigger.event_types[0], {}, {})
    if not trigger.when(context):
        return False, None
    return True, trigger.input(context)


def test_returned_trigger_behaves_as_the_raw_form_on_returned_and_park() -> None:
    trigger = _stepper_trigger(calculator_ci_session(turns=_TURNS))
```

**`../substrate-ui/tests/orchestration/session/test_scripted_session_declaration.py`**, lines 77–80 before the edit above, the end of the file. Old:

```python
    for kind, payload, expected in cases:
        assert _fire(reg, kind, payload) == expected, (kind, payload)
    assert _fire(reg, "Returned", {"turn_index": 0, "reason": "r"}) == (True, {"turn_index": 1})
    assert _fire(reg, "Returned", {"turn_index": 2, "reason": "r"}) == (False, None)
```

New:

```python
    for kind, payload, expected in cases:
        assert _fire(trigger, kind, payload) == expected, (kind, payload)
    first, last = {"turn_index": 0, "reason": "r"}, {"turn_index": 2, "reason": "r"}
    assert _fire(trigger, "Returned", first) == (True, {"turn_index": 1})
    assert _fire(trigger, "Returned", last) == (False, None)
```

**`../substrate-ui/tests/orchestration/session/test_session_topology_refuses_all_completed.py`**, lines 28–45. Old:

```python
def _open_scaffold() -> tuple[Topology, "TerminationPolicy | None"]:
    topo = session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            seed="hi",
            tools={},
            session_id="sess-1",
            workspace_path="/tmp/x",
        )
    )
    reg = topo.to_registration()
    return topo, reg.termination


def test_scaffold_termination_passes_refusal() -> None:
    _, termination = _open_scaffold()
    assert termination is not None
    refuse_all_completed(termination)
```

New:

```python
def _scaffold_termination() -> TerminationPolicy:
    session = session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            seed="hi",
            tools={},
            session_id="sess-1",
            workspace_path="/tmp/x",
        )
    )
    return session.termination_policy


def test_scaffold_termination_passes_refusal() -> None:
    refuse_all_completed(_scaffold_termination())
```

**`../substrate-ui/tests/orchestration/session/test_session_topology_refuses_all_completed.py`**, lines 107–110 before the edit above. Old:

```python
def test_termination_name_lists_all_ten_triggers_and_no_all_completed() -> None:
    _, termination = _open_scaffold()
    assert termination is not None
    assert "pause_await_input" in termination.name
```

New:

```python
def test_termination_name_lists_all_ten_triggers_and_no_all_completed() -> None:
    termination = _scaffold_termination()
    assert "pause_await_input" in termination.name
```

**`../substrate-ui/tests/orchestration/session/test_session_topology_refuses_all_completed.py`**, line 18. Old:

```python
from substrate import RegistrationError, TerminationPolicy, Topology, quiescence
```

New:

```python
from substrate import RegistrationError, TerminationPolicy, quiescence
```

### Content assertions

- `sh -c '! grep -nE "to_registration|\bRegistration\b" tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_topology_refuses_all_completed.py'`

### Command exit codes

- `uv run --project . ruff check tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_topology_refuses_all_completed.py` returns 0
- `uv run --project . ruff format --check tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_topology_refuses_all_completed.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_topology_refuses_all_completed.py -q -p no:cacheprovider` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add tests/orchestration/session/test_scripted_session_declaration.py tests/orchestration/session/test_session_topology_refuses_all_completed.py
git commit -m "pass 3, card 242: the declaration and refusal tests read the Topology"
```

## observation contract

None; the card changes no behavior.

## rules

- 12: two tests looked the Trigger up in the same words; one function does it now.
- 14: the helper gives the one thing its callers use; neither read the Topology it also gave.
- 21: the Trigger is fired with what a run gives it.

## done criteria

Both files pass and name no `Registration`.

## notes

That the CI session can be lowered, which `hasattr(topo, "to_registration")` stood for, is now asked of it: `validate()` is what a run calls first.

`event_types[0]` is `Returned`, the type the `Registration` held as `on`, so a `Park` is decoded as it was (pass 2, card 109).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
