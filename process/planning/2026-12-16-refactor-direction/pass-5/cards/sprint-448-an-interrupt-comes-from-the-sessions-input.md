---
id: 448
status: pending
phase: 5
pass_kind: functional
---

# Sprint 448 — an interrupt comes from the session's input

*Committed in substrate-ui.*

## scope

The `InterruptRequested` of a soft interrupt during a tool comes from `SESSION_INPUT`, through `Runtime.start_producer`. Every case of an interrupt stops what it stops today. `interrupt.py` is cut into named steps.

## prerequisites

- 443 (the session declares `SESSION_INPUT`)
- 447 (gives `once_the_turn_has_begun`, and changes `interrupt.py` and `scripts/complexity_baseline.json`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "Interrupts stop what they stop today"
- `topologies/session/session_inputs/interrupt.py`, as card 447 leaves it
- `topologies/session/session_inputs/input_producer.py`
- `topologies/session/turn_execution/handles.py`
- `topologies/session/turn_execution/threads.py`, as card 447 leaves it, `once_the_turn_has_begun`
- `tests/orchestration/session/test_interrupt_end_to_end.py`

## signal contract

### Emits

- none; no tag of the trace changes. On the record, `InterruptRequested` comes from `session_input`

### Consumes

- the files under `context_files`

### Invariants

- A hard interrupt cancels the live model, or else the live tool. A soft one cancels the model, and during a tool records the request and cancels nothing.
- A child is reached by its `record_root`; an interrupt that comes before the loop is kept on the handle.
- An interrupt that comes while a later turn loads, kept on the handle or waiting in the loop's queue, waits until the message is recorded and then cancels the model, as card 447 leaves it.
- The three answers stay: the Producer cancelled, `{"kind": "pending", …}` and `{"kind": "signal", "instance": "soft", "parent": None}`; and `None` when there is nothing to stop.
- The cancel is `Runtime.cancel_producer`, with the cause and the caller it has today.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/session_inputs/interrupt.py`
- `tests/orchestration/session/test_interrupt_end_to_end.py`, how it sends the request, and `tests/orchestration/fixtures/characterization/interrupt_e2e.frames.json`, written again
- `tests/orchestration/registry/test_interrupt_pending.py`, one new test
- `scripts/complexity_baseline.json`, one entry goes
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`topologies/session/session_inputs/interrupt.py`**, the whole file below its two license lines. New:

```python
"""A soft or hard interrupt of a running turn: which live Producer is cancelled, the soft
`InterruptRequested`, and the pending interrupt that waits for the turn's loop."""

from __future__ import annotations

import asyncio
import concurrent.futures
from typing import Any

from substrate import Initial, Runtime
from topologies.session.events import InterruptRequested
from topologies.session.session_inputs.input_producer import SESSION_INPUT
from topologies.session.session_vocabulary.kinds import SessionProducerKind
from topologies.session.turn_execution.handles import RunningTurns
from topologies.session.turn_execution.handles import TurnHandle
from topologies.session.turn_execution.threads import once_the_turn_has_begun

ANSWER_SECONDS = 1.0
PENDING_INTERRUPT: dict[str, Any] = {"kind": "pending", "instance": "", "parent": None}
SOFT_SIGNAL: dict[str, Any] = {"kind": "signal", "instance": "soft", "parent": None}

type InterruptAnswer = dict[str, Any] | None


class Interrupter:
    def __init__(self, running_turns: RunningTurns) -> None:
        self._running_turns = running_turns

    def interrupt(
        self, session_id: str, *, tier: str = "hard", record_root: str | None = None
    ) -> InterruptAnswer:
        if tier not in ("soft", "hard"):
            raise ValueError(f"tier must be 'soft' or 'hard', got {tier!r}")
        handle = self._running_turns.get(session_id)
        if handle is None:
            return None
        if handle.loop is None or handle.runtime is None:
            return _keep(session_id, handle, tier) if record_root is None else None
        own = (handle.runtime, handle.loop)
        target = own if record_root is None else self._child_at(record_root)
        if target is None:
            return None
        answer = schedule_cancel(session_id, *target, tier, record_root)
        if answer is None:
            return None
        try:
            return answer.result(timeout=ANSWER_SECONDS)
        except concurrent.futures.TimeoutError:
            return dict(PENDING_INTERRUPT)

    def _child_at(self, record_root: str) -> tuple[Runtime, asyncio.AbstractEventLoop] | None:
        handle = self._running_turns.running_handle_at(record_root)
        if handle is None or handle.runtime is None or handle.runtime.loop is None:
            return None
        return handle.runtime, handle.runtime.loop


def _keep(session_id: str, handle: TurnHandle, tier: str) -> InterruptAnswer:
    handle.pending = (session_id, tier)
    if handle.loop is not None and handle.runtime is not None:
        schedule_cancel(session_id, handle.runtime, handle.loop, tier)
    return dict(PENDING_INTERRUPT)


def schedule_cancel(
    session_id: str,
    runtime: Runtime,
    loop: asyncio.AbstractEventLoop,
    tier: str,
    record_root: str | None = None,
) -> concurrent.futures.Future[InterruptAnswer] | None:
    answer: concurrent.futures.Future[InterruptAnswer] = concurrent.futures.Future()

    def stop() -> None:
        try:
            answer.set_result(_stop_what_is_live(session_id, runtime, tier, record_root))
        except Exception as exc:  # noqa: BLE001 — carried to the thread that asked
            answer.set_exception(exc)

    try:
        loop.call_soon_threadsafe(once_the_turn_has_begun, runtime, stop)
    except RuntimeError:
        return None
    return answer


def _stop_what_is_live(
    session_id: str, runtime: Runtime, tier: str, record_root: str | None
) -> InterruptAnswer:
    at_the_child = f"@{record_root}" if record_root else ""
    caller = f"daemon:interrupt-{tier}{at_the_child}"
    model = _first_live(runtime, SessionProducerKind.MODEL)
    tool = _first_live(runtime, SessionProducerKind.TOOL)
    if model is not None:
        return runtime.cancel_producer(model, cause="external", caller=caller)
    if tool is None:
        return None
    if tier == "hard":
        return runtime.cancel_producer(tool, cause="external", caller=caller)
    request = InterruptRequested(session_id=session_id, tier=tier, source=caller)
    runtime.start_producer(Initial(SESSION_INPUT, request))
    return dict(SOFT_SIGNAL)


def _first_live(runtime: Runtime, kind: SessionProducerKind) -> str | None:
    live = runtime.live_instances().items()
    return next((instance for instance, its_kind in live if its_kind == kind), None)
```

2. **`tests/orchestration/session/test_interrupt_end_to_end.py`**. In its docstring. Old:

```
`tests/test_inject_event.py` verifies the kernel primitive.
`tests/test_prompt_fragment_interrupt.py` verifies the fragment producer
in a minimal isolated topology. This test wires the full session
topology and injects an `InterruptRequested` envelope while a tool is running.

The test verifies:
 - InterruptRequested lands on the record with producer=null.
```

New:

```
`test_prompt_fragment_interrupt.py` verifies the fragment producer
in a minimal isolated topology. This test wires the full session
topology and sends an `InterruptRequested` through its input Producer while a tool is running.

The test verifies:
 - InterruptRequested lands on the record from `session_input`.
```

Its imports. Old:

```python
from substrate import Runtime, read_record
```

New:

```python
from substrate import Initial, Runtime, read_record
```

Old:

```python
from topologies.session.events import UserMessage
```

New:

```python
from topologies.session.events import UserMessage
from topologies.session.session_inputs.input_producer import SESSION_INPUT
```

In `_watch_and_inject`. Old:

```python
        runtime.inject_event(
            InterruptRequested(
                session_id="s_interrupt_e2e",
                tier="soft",
                source="test:e2e-injection",
            )
        )
```

New:

```python
        request = InterruptRequested(
            session_id="s_interrupt_e2e", tier="soft", source="test:e2e-injection"
        )
        runtime.start_producer(Initial(SESSION_INPUT, request))
```

Old:

```python
def test_interrupt_lands_on_record_producer_null(tmp_path):
```

New:

```python
def test_an_interrupt_lands_on_the_record_from_the_sessions_input(tmp_path):
```

Old:

```python
    assert marks[0].get("producer") is None
```

New:

```python
    assert marks[0]["producer"]["kind"] == "session_input"
```

In `test_the_model_step_after_the_interrupt_records_its_own_prompt` nothing changes: the input Producer starts before the tool's result.

3. The pinned frame stream:

```
SUBSTRATE_REGENERATE_FIXTURES=1 uv run --project . python -m pytest -q -p no:cacheprovider tests/orchestration/session/test_interrupt_end_to_end.py::test_interrupt_frame_stream_is_pinned
```

4. **`tests/orchestration/registry/test_interrupt_pending.py`**. Its imports. Old:

```python
import threading
import time
```

New:

```python
import asyncio
import threading
import time
```

At its end, a new test, with the tool it needs:

```python


class _HeldTool:
    def __init__(self) -> None:
        self.has_begun = threading.Event()
        self.may_end = threading.Event()

    def run(self, _arguments: list[Any], _context: Any = None) -> str:
        self.has_begun.set()
        assert self.may_end.wait(30)
        return "held"


def test_a_soft_interrupt_of_a_tool_is_recorded_and_cancels_nothing(tmp_path: Path) -> None:
    held = _HeldTool()
    session = session_topology(
        config=session_config(
            driver=DeterministicResponder(seed=0),
            tools={"hold": Tool("hold", "hold()", True, held.run)},
            script=[("hold", [])],
            session_id=SID,
            workspace_path=str(tmp_path),
            first_turn_user_message=UserMessage(
                text="hold", turn_index=0, assembled_prompt="", slash_source="user"
            ),
        )
    )
    turns, handle, record = RunningTurns(), TurnHandle(), tmp_path / "record"
    turns.enter(SID, handle)
    worker = threading.Thread(
        target=lambda: threads.run_on_worker(
            lambda runtime: runtime.run(session),
            record,
            verb="run",
            timeout_seconds=60,
            handle_out=handle,
            on_pending_interrupt=lambda *_arguments: None,
        )
    )
    worker.start()
    try:
        assert held.has_begun.wait(30)
        answer = Interrupter(turns).interrupt(SID, tier="soft")
    finally:
        held.may_end.set()
        worker.join(60)

    events = list(read_record(record))
    assert answer == {"kind": "signal", "instance": "soft", "parent": None}
    (request,) = [event for event in events if event["kind"] == "InterruptRequested"]
    assert request["producer"]["kind"] == "session_input"
    assert request["payload"]["source"] == "daemon:interrupt-soft"
    assert PRODUCER_CANCELLED not in [event["kind"] for event in events]
```

and for it, among the imports. Old:

```python
from substrate import read_record
```

New:

```python
from substrate import PRODUCER_CANCELLED, read_record
```

Old:

```python
from topologies.session.session_inputs.interrupt import PENDING_INTERRUPT
```

New:

```python
from substrate_tools import Tool
from topologies.session.session_inputs.interrupt import PENDING_INTERRUPT, Interrupter
from topologies.session.turn_execution import threads
from topologies.session.turn_execution.handles import RunningTurns, TurnHandle
```

5. **`scripts/complexity_baseline.json`**, the entry goes:

```json
    {
      "path": "topologies/session/session_inputs/interrupt.py",
      "function": "Interrupter.interrupt",
      "complexity": 12
    },
```

6. **`WORKING_AGREEMENT.md`**, the row of `Interrupter`. Old:

```
that a soft interrupt of a tool injects `InterruptRequested` and a hard one cancels the tool,
```

New:

```
that a soft interrupt of a tool sends `InterruptRequested` through `SESSION_INPUT` and a hard one cancels the tool,
```

### Content assertions

- `sh -c '! grep -nE "inject_event" topologies/session/session_inputs/interrupt.py tests/orchestration/session/test_interrupt_end_to_end.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/session_inputs tests/orchestration/session tests/orchestration/registry` returns 0
- `uv run --project . ruff format --check topologies/session/session_inputs tests/orchestration/session tests/orchestration/registry` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,BLE001,D100,D400 topologies/session/session_inputs/interrupt.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/session_inputs/interrupt.py tests/orchestration/registry/test_interrupt_pending.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/inputs tests/orchestration/registry tests/orchestration/delegation tests/orchestration/session/test_interrupt_end_to_end.py tests/orchestration/session/test_interrupt_during_bootstrap.py tests/orchestration/session/test_reply_and_return.py tests/orchestration/session_ending tests/orchestration/test_modules_import_alone.py tests/test_server_session_interrupt.py tests/test_end_interrupts_running_turn_107.py tests/test_shutdown_interrupts_running_turn_101.py tests/test_esc_while_a_long_session_loads.py tests/test_quit_clocks_519.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

Each case has its test: a model cancelled (`test_server_session_interrupt.py`), a child by its record root and an interrupt before the loop (`test_running_handles.py`, `test_interrupt_pending.py`), an interrupt while a later turn loads (`test_interrupt_pending.py`, `test_esc_while_a_long_session_loads.py`), a tool told softly (the new test), the fragment in the next prompt (`test_interrupt_end_to_end.py`), the quit (`test_quit_clocks_519.py`). On the record, `InterruptRequested` names `session_input`.

## rules

- 14: the answer, the wait for it and the stop itself are three functions; the case is chosen in one, with the first that fits returned.
- 16: the two fixed answers are named once each; `InterruptAnswer` is the type of all.
- 18: the stop is handed the `Runtime`; it reaches for nothing.
- 19: an error raised on the loop reaches the thread that asked.

## done criteria

No module under `session_inputs/` but `append.py` calls `inject_event`, and every interrupt does what it did.

## notes

The committed frame stream changes by design (C9): the request has a Producer, and that Producer's start and end stand beside it.

When the turn pauses between the start and the event, the request is not recorded. `inject_event` lost it only once the run had stopped. The gap is one turn of the loop, and during a tool the run cannot pause: a `Returned` needs the tool to end and a model to answer.

A stop waits only while `session_input` is the one live Producer. Beside a model or a tool, for a save in a running turn, it does not wait.

The last test calls `Runtime.run` as the dispatcher does for a first turn.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its tests, one concept.
