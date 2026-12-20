---
id: 004
status: pending
phase: 5
pass_kind: functional
---

# Sprint 004 — `start_producer` returns the instance it starts

## scope

`Runtime.start_producer(initial)` returns the instance of the Producer it starts, the same one that stands on that Producer's events in the record. An input that cannot be recorded raises `RegistrationError` to the caller.

## prerequisites

- 003 (writes `prepare_outside_start`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The core" under "What pass 5 changes"
- `src/substrate/topology/runtime.py`
- `src/substrate/topology/run_start.py`, as card 003 leaves it
- `tests/topology/test_runtime.py`

## signal contract

### Emits

- `substrate.TriggerFired`, as today; no new kind

### Consumes

- the files under `context_files`

### Invariants

- `resume_with` still records an input it cannot record as `substrate.InputBuildFailed` and pauses again.
- `start_producer` still refuses a Producer the Topology does not declare, and a call before the run.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/runtime.py`
- `tests/topology/test_runtime.py`

### Edits

Line numbers are those of the files at `de6c351f`.

**`src/substrate/topology/runtime.py`**, line 45. Old:

```python
from .run_start import initial_start, restore_run
```

New:

```python
from .run_start import initial_start, prepare_outside_start, restore_run
```

**`src/substrate/topology/runtime.py`**, lines 147–150. Old:

```python
    def start_producer(self, initial: Initial[Any]) -> None:
        live = self._live_run("start_producer")
        live.topology.refuse_undeclared(initial)
        live.bus.put(initial_start(live.record, initial))
```

New:

```python
    def start_producer(self, initial: Initial[Any]) -> str:
        live = self._live_run("start_producer")
        live.topology.refuse_undeclared(initial)
        start = prepare_outside_start(live.record, initial)
        live.bus.put(start)
        return start.producer.instance
```

**`tests/topology/test_runtime.py`**, line 97. Old:

```python
async def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path):
```

New:

```python
async def _call_while_it_runs(runtime, call):
    async def call_once_it_runs():
        while not runtime.is_running():
            await asyncio.sleep(0)
        return call()

    _, returned = await asyncio.gather(runtime.run(_publishing()), call_once_it_runs())
    return returned


async def test_a_producer_started_from_outside_is_found_by_its_instance(tmp_path):
    runtime = Runtime(tmp_path)

    instance = await _call_while_it_runs(
        runtime, lambda: runtime.start_producer(Initial(_APPROVER, Approved(by="ada")))
    )

    emitted = [
        frame["kind"] for frame in _events(tmp_path) if frame["producer"]["instance"] == instance
    ]
    assert emitted == ["Approved"]


async def test_an_outside_input_that_cannot_be_recorded_is_refused_to_the_caller(tmp_path):
    runtime = Runtime(tmp_path)

    def start_with_an_object():
        with pytest.raises(RegistrationError, match='the input of "approve" cannot be recorded'):
            runtime.start_producer(Initial(_APPROVER, object()))

    await _call_while_it_runs(runtime, start_with_an_object)

    assert INPUT_BUILD_FAILED not in [frame["kind"] for frame in read_record(tmp_path)]


async def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path):
```

### Content assertions

- `grep -q "def start_producer(self, initial: Initial\[Any\]) -> str:" src/substrate/topology/runtime.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/runtime.py tests/topology/test_runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_runtime.py tests/producer/test_input_producer.py tests/runtime/test_inject_event.py tests/test_structure.py` returns 0

## observation contract

A live run is given an event from outside. The record holds one `Approved` whose `producer.instance` is the value the call returned. A call with an object the record cannot hold raises, and the record names no failure.

## rules

- 12: it uses `prepare_outside_start` and `ProducerStart.producer`.
- 14: the method starts a Producer and gives its name back, as `asyncio.create_task` gives back the task.
- 19: the refusal reaches the caller, who can act on it.

## done criteria

The caller can find its event in the record.

## notes

Before this card a bad input was recorded as `InputBuildFailed` and the caller was told nothing. The form asks for the change. No committed record changes: no example and no conformance check starts a Producer from outside with an input the record refuses.

Through `loop.call_soon_threadsafe` the value returned is lost; the app's card that needs it calls from a function that keeps it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
