---
id: 468
status: pending
phase: 5
pass_kind: finish
---

# Sprint 468 — a turn's thread gives back what the turn gave

*Committed in substrate-ui.*

## scope

`run_on_worker` in `turn_execution/threads.py` returns the type its coroutine returns. The outcome crosses from the worker's thread in a `concurrent.futures.Future`, which holds a result, a failure or a cancellation. It crossed in a dict with a key for each.

## prerequisites

- 447 (changes the imports of `threads.py` and how a run in flight is told to stop; its dispatcher calls `run_on_worker` and reads a `RunResult`)
- 459 (gives `runtime_setup.py` its docstring)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/turn_execution/threads.py`, as card 447 leaves it
- `topologies/session/turn_execution/dispatcher.py`, as card 447 leaves it
- `topologies/session/turn_execution/handles.py`
- `tests/orchestration/turns/test_threads.py`
- `tests/orchestration/support/turn_threads.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `run_on_worker` keeps its name, its parameters and the words of its two `TimeoutError`s. An error of the coroutine reaches the caller as it was raised, a `TimeoutError` of its own too.
- `_STOP_GRACE_S`, `RunInFlight`, `wait_all_set`, `stop_in_flight`, `QUIT_CAUSE` and `QUIT_CALLER` stay.
- `once_the_turn_has_begun` stays, and a turn past its time while it loads still waits for its message: the stop goes through `stop_in_flight`, as today. The last two tests of `test_turn_input.py` hold it.
- The loop is closed before the caller goes on.

## artifact contract

### Files created

- none

### Files modified

- `topologies/session/turn_execution/threads.py`

### Edits

**`topologies/session/turn_execution/threads.py`**, its imports. Old:

```python
from collections.abc import Callable, Coroutine, Sequence
from dataclasses import dataclass
```

New:

```python
from collections.abc import Callable, Coroutine, Sequence
from concurrent.futures import Future
from dataclasses import dataclass
```

Its last function, `run_on_worker`, whole. New:

```python
def _stop_late_turn(handle: TurnHandle, done: threading.Event) -> None:
    def still_running() -> list[RunInFlight]:
        if done.is_set():
            return []
        return [RunInFlight(handle.loop, handle.task, handle.runtime, done)]

    stop_in_flight(
        still_running,
        cause="timeout",
        caller="turn_sync:timeout",
        grace_seconds=_STOP_GRACE_S,
    )


def run_on_worker[T](
    start: Callable[[Runtime], Coroutine[Any, Any, T]],
    record_root: Path,
    *,
    verb: str,
    timeout_seconds: float | None,
    handle_out: TurnHandle,
    on_pending_interrupt: Callable[[str, Runtime, asyncio.AbstractEventLoop, str], object],
) -> T:
    outcome: Future[T] = Future()
    ready = threading.Event()
    done = threading.Event()

    def worker() -> None:
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            runtime = create_runtime(record_root)
            task = loop.create_task(start(runtime))
            handle_out.loop = loop
            handle_out.task = task
            handle_out.runtime = runtime
            if handle_out.pending is not None:
                session_id, tier = handle_out.pending
                on_pending_interrupt(session_id, runtime, loop, tier)
            ready.set()
            outcome.set_result(loop.run_until_complete(task))
        except asyncio.CancelledError:
            outcome.cancel()
        except Exception as exc:  # noqa: BLE001 — carried to the caller, who raises it
            outcome.set_exception(exc)
        finally:
            loop.close()
            done.set()

    threading.Thread(target=worker, daemon=True).start()
    if not done.wait(timeout_seconds):
        ready.wait(1.0)
        _stop_late_turn(handle_out, done)
        raise TimeoutError(
            f"TurnDispatcher.turn_sync: {verb} against {record_root} exceeded "
            f"{timeout_seconds}s and was cancelled"
        )
    if outcome.cancelled():
        raise TimeoutError(f"{verb} against {record_root} was cancelled")
    return outcome.result(timeout=0)
```

### Content assertions

- `sh -c '! grep -nE "box|-> Any:" topologies/session/turn_execution/threads.py'`

### Command exit codes

- `uv run --project . ruff check topologies/session/turn_execution` returns 0
- `uv run --project . ruff format --check topologies/session/turn_execution` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,FBT001,SLF001,D100,D400 topologies/session/turn_execution` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/turn_execution/threads.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/turns tests/orchestration/stopping tests/orchestration/registry tests/orchestration/session/test_interrupt_during_bootstrap.py tests/orchestration/test_modules_import_alone.py tests/test_end_interrupts_running_turn_107.py tests/test_shutdown_interrupts_running_turn_101.py -k "not real_model" -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior. `test_threads.py` has a case for each outcome: a result, an error, a cancellation and a turn past its time, with the words of each; and for the interrupt kept before the loop existed.

## rules

- 12: the standard library has the box: `concurrent.futures.Future`.
- 14: stopping a turn that is late is a step with its own name.
- 16: the type of the result follows from the coroutine.

## done criteria

mypy knows that the dispatcher gets a `RunResult`.

## notes

`done` stays beside the future, because the future is settled before the loop is closed, and the stop of the runs in flight waits for the same event.

`result(timeout=0)` never waits: `done` is set. Were the worker to end by an exception that is no `Exception`, the caller would get a `TimeoutError`, where it got a `KeyError`.

A probe ran a coroutine that returned, one that failed, one that raised its own `TimeoutError` and one that was cancelled through such a future. Each came back as said here, and mypy found the type of the result.

`RunInFlight` is the module's older `@dataclass` and stays until the annotations come out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
