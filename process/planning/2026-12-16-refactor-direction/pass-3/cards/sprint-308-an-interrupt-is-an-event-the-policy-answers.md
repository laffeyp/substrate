---
id: 308
status: pending
phase: 3
pass_kind: functional
---

# Sprint 308 — an interrupt is an event the policy answers, and a test holds it

## scope

`tests/topology/test_runtime.py` gains one test. In a live run, a Producer that stays running emits `InterruptRequested`, the TerminationPolicy answers cancel-others, and the other Producer is cancelled. The test starts the run with `Topology.run` and calls nothing of the `Runtime`. No code of the library changes.

## prerequisites

- 134 (creates `tests/topology/test_runtime.py`)
- 148 (adds `Topology.run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 5, "Interrupts"
- `src/substrate/termination/recipes.py`
- `tests/topology/test_runtime.py`

## signal contract

### Emits

- none — a test of what the library does today

### Consumes

- the files under `context_files`

### Invariants

- No existing test changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_runtime.py`

### Edits

**`tests/topology/test_runtime.py`**, line 3. Old:

```python
"""Tests a Producer started from outside its run, and a paused run resumed with one."""
```

New:

```python
"""Tests what reaches a run from outside: a Producer, a resumption, and an interrupt."""
```

**`tests/topology/test_runtime.py`**, line 10. Old:

```python
from substrate.event.kinds import INPUT_BUILD_FAILED, TERMINATION_MATCHED
```

New:

```python
from substrate.event.kinds import INPUT_BUILD_FAILED, PRODUCER_CANCELLED, TERMINATION_MATCHED
```

**`tests/topology/test_runtime.py`**, line 14. Old:

```python
from substrate.termination.recipes import any_of, pause_await_input
```

New:

```python
from substrate.termination.recipes import (
    any_of,
    cancel_all_others,
    finalise_on,
    pause_await_input,
)
```

**`tests/topology/test_runtime.py`**, lines 29–30. Old:

```python
class Published(Struct, frozen=True):
    by: str
```

New:

```python
class Published(Struct, frozen=True):
    by: str


class InterruptRequested(Struct, frozen=True):
    by: str
```

**`tests/topology/test_runtime.py`**, lines 60–61. Old:

```python
def _is_waiting(context):
    return context.counts("Drafted") == 1 and context.counts("Approved") == 0
```

New:

```python
def _is_waiting(context):
    return context.counts("Drafted") == 1 and context.counts("Approved") == 0


def _is_interrupt(context):
    return context.event is not None and context.event.kind == "InterruptRequested"
```

**`tests/topology/test_runtime.py`**, lines 121–122. Old:

```python
async def test_a_runtime_drives_one_run(tmp_path):
    runtime = Runtime(tmp_path)
```

New:

```python
@pytest.mark.timeout(15)
async def test_an_event_from_a_producer_that_stays_running_cancels_another(tmp_path):
    requests = asyncio.Queue()
    has_begun = asyncio.Event()

    async def listen(_input):
        while True:
            yield await requests.get()

    async def work(_input):
        has_begun.set()
        await asyncio.Event().wait()
        yield Drafted(words=0)

    async def interrupt_once_it_works():
        await has_begun.wait()
        requests.put_nowait(InterruptRequested(by="ada"))

    listener = Producer(listen, (InterruptRequested,))
    worker = Producer(work, (Drafted,))
    topology = Topology(
        producers=(listener, worker),
        initial=(Initial(listener, None), Initial(worker, None)),
        termination=any_of(cancel_all_others(_is_interrupt), finalise_on(PRODUCER_CANCELLED)),
    )

    result, _ = await asyncio.gather(topology.run(tmp_path), interrupt_once_it_works())

    assert result.status == "finalised"
    cancelled = [
        frame["payload"] for frame in read_record(tmp_path) if frame["kind"] == PRODUCER_CANCELLED
    ]
    assert [(end["producer"]["kind"], end["cause"]) for end in cancelled] == [("work", "policy")]


async def test_a_runtime_drives_one_run(tmp_path):
    runtime = Runtime(tmp_path)
```

### Content assertions

- `grep -q "def test_an_event_from_a_producer_that_stays_running_cancels_another" tests/topology/test_runtime.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_runtime.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- One `substrate.ProducerCancelled`, for the Producer `work`, with `cause` `policy`. None for `listen`, which still runs when the run is finalised.

## rules

- 12: the policy is made of the recipes `any_of`, `cancel_all_others` and `finalise_on`; the outside world is an `asyncio.Queue`, as the daemon's would be.
- 20: the test awaits both the run and the coroutine that asks for the interrupt.
- 21: the test is named for the behavior, declares a Topology as its author does, and reads the record.

## done criteria

The plan's line on interrupts has a test: what stops a Producer of a live run is the policy, for an event from another Producer.

## notes

The plan, pass 5: "An interrupt is an event from outside, so it comes from a Producer (comment 11), and what it stops is the TerminationPolicy's to decide … Nothing outside a run calls into it."

The run ends on the cancellation and not on quiescence, because a Producer that stays running never lets a run go quiescent. The session's policy has the same need.

The test was typed into a file outside the repository and run there against the library at `0dca9921`: it passes. So it guards the form that pass 5 moves the session to, and does not depend on cards 301 to 307.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
