---
id: 043
status: pending
phase: 4
pass_kind: functional
---

# Sprint 043 — how a command drives a run

## scope

`cli/utils.py` gains what `run` and `resume` each write for themselves today: the three options they share, `follow_run`, which prints a run's events while it goes on, `exit_on_failure`, which turns a failure into its exit code, and `EXIT_CODES`, the code of each status. The console gets its public name, `console`. `_err` and `_drive_maybe_tailing` stay until card 054. `tests/cli/test_utils.py` covers the two functions.

## prerequisites

- 042 (changes both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/utils.py`
- `src/substrate/cli/run.py`
- `src/substrate/cli/resume.py`
- `src/substrate/record/live.py`
- `tests/cli/test_utils.py`

## signal contract

### Emits

- none — `follow_run` reads the record and writes nothing to it

### Consumes

- the files under `context_files`

### Invariants

- The codes stay: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock, 130 interrupt.
- The error of a run reaches the caller of `follow_run` as it was raised, in no group.
- Every event in the record is printed before `follow_run` returns or raises, also when the run is interrupted.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/utils.py`
- `tests/cli/test_utils.py`

### Edits

**`src/substrate/cli/utils.py`**, the imports, as cards 041 and 042 leave them. Old:

```python
import uuid
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any

import click
from rich.console import Console

from substrate.event import Event, ProducerRef
```

New:

```python
import uuid
from collections.abc import Coroutine, Iterator
from contextlib import contextmanager
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any

import click
import msgspec
from rich.console import Console

from substrate.bus.phase import RunStatus
from substrate.event import Event, ProducerRef
```

**`src/substrate/cli/utils.py`**, the last imports. Old:

```python
from substrate.record.live import attach
from substrate.topology.topology import Topology
from substrate.utils import describe_error
```

New:

```python
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.live import LiveRecord, attach
from substrate.topology.run_result import RunResult
from substrate.topology.topology import Topology
from substrate.utils import describe_error
```

**`src/substrate/cli/utils.py`**, the end of the exit codes and the console. Old:

```python
EXIT_SIGINT = 130

_err = Console(stderr=True, markup=False, soft_wrap=True)
```

New:

```python
EXIT_SIGINT = 130
EXIT_CODES: dict[RunStatus, int] = {
    RunStatus.FINALISED: EXIT_OK,
    RunStatus.FAILED: EXIT_FAILED,
    RunStatus.PAUSED: EXIT_PAUSED,
}

_TAIL_POLL_S = 0.02

console = Console(stderr=True, markup=False, soft_wrap=True)
_err = console

topology_module_option = click.option(
    "--topology-module",
    help="path/to/module.py:attribute — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
tail_option = click.option(
    "--tail", is_flag=True, help="stream events to stderr while the run progresses"
)
verbose_option = click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)
```

**`src/substrate/cli/utils.py`**, the start of `_drive_maybe_tailing`. Old:

```python
async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
```

New:

```python
def _print_new_events(live: LiveRecord, *, lifecycle: bool) -> None:
    for frame in live.read_new():
        if lifecycle or not is_reserved(frame["kind"]):
            console.print(format_event_line(msgspec.convert(frame, Event)))


async def follow_run(
    run: Coroutine[Any, Any, RunResult], record_root: Path, *, lifecycle: bool
) -> RunResult:
    live = attach(record_root)
    running = asyncio.create_task(run)
    try:
        while not running.done():
            _print_new_events(live, lifecycle=lifecycle)
            await asyncio.wait({running}, timeout=_TAIL_POLL_S)
        return await running
    finally:
        running.cancel()
        await asyncio.wait({running})
        _print_new_events(live, lifecycle=lifecycle)


@contextmanager
def exit_on_failure(record_root: Path) -> Iterator[None]:
    try:
        yield
    except KeyboardInterrupt:
        code = EXIT_SIGINT
    except click.ClickException as error:
        console.print(f"[config] {error.message}")
        code = EXIT_CONFIG
    except BusLockedError as error:
        console.print(f"[lock] {error}")
        code = EXIT_LOCKED
    except (RegistrationError, UnsupportedPlatformError) as error:
        console.print(f"[config] {describe_error(error)}")
        code = EXIT_CONFIG
    else:
        return
    click.echo(str(record_root))
    sys.exit(code)


async def _drive_maybe_tailing(coro: Any, record_root: Path, tail_live: bool, verbose: bool) -> Any:
```

**`tests/cli/test_utils.py`**, the imports, as card 042 leaves them. Old:

```python
from pathlib import Path

import click
import pytest

from substrate.cli.utils import format_event_line, load_attribute, load_topology
from substrate.event import Event, ProducerRef
```

New:

```python
import asyncio
from pathlib import Path

import click
import pytest
from msgspec import Struct

from substrate.bus.phase import RunStatus
from substrate.cli.utils import (
    EXIT_CONFIG,
    EXIT_LOCKED,
    EXIT_SIGINT,
    exit_on_failure,
    follow_run,
    format_event_line,
    load_attribute,
    load_topology,
)
from substrate.event import Event, ProducerRef
from substrate.exceptions import BusLockedError, RegistrationError
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
```

**`tests/cli/test_utils.py`**, the end of the file. Old:

```python
    assert line.split() == ["seq=4", "Note", "producer=write[01J]", "text=tides"]
```

New:

```python
    assert line.split() == ["seq=4", "Note", "producer=write[01J]", "text=tides"]


@pytest.mark.parametrize(("lifecycle", "are_shown"), [(False, False), (True, True)])
async def test_a_followed_run_prints_its_events(
    tmp_path: Path, capsys: pytest.CaptureFixture[str], lifecycle: bool, are_shown: bool
) -> None:
    result = await follow_run(_ESSAY.run(tmp_path), tmp_path, lifecycle=lifecycle)

    printed = capsys.readouterr().err
    assert result.status is RunStatus.FINALISED
    assert "text=tides" in printed
    assert ("substrate.RunFinalised" in printed) is are_shown


async def test_a_followed_run_passes_on_its_error(tmp_path: Path) -> None:
    with pytest.raises(RegistrationError, match="no initial producer"):
        await follow_run(Topology().run(tmp_path), tmp_path, lifecycle=False)


async def test_an_interrupted_run_prints_every_event_it_recorded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    written = asyncio.Event()

    async def write_and_wait(topic):
        yield Note(text=topic)
        yield Note(text=f"more on {topic}")
        written.set()
        await asyncio.Event().wait()

    writer = Producer(write_and_wait, (Note,))
    essay = Topology(producers=(writer,), initial=(Initial(writer, "tides"),))
    following = asyncio.create_task(follow_run(essay.run(tmp_path), tmp_path, lifecycle=True))
    await written.wait()

    following.cancel()
    with pytest.raises(asyncio.CancelledError):
        await following

    printed = [line.split()[0] for line in capsys.readouterr().err.splitlines()]
    recorded = [f"seq={frame['seq']}" for frame in read_record(tmp_path)]
    assert len(recorded) > 1
    assert printed == recorded


@pytest.mark.parametrize(
    ("failure", "code", "line"),
    [
        (KeyboardInterrupt(), EXIT_SIGINT, ""),
        (click.ClickException("no module"), EXIT_CONFIG, "[config] no module\n"),
        (BusLockedError("held"), EXIT_LOCKED, "[lock] held\n"),
        (RegistrationError("no part"), EXIT_CONFIG, "[config] RegistrationError: no part\n"),
    ],
)
def test_a_failure_leaves_with_its_exit_code_and_the_record_root(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    failure: BaseException,
    code: int,
    line: str,
) -> None:
    with pytest.raises(SystemExit) as leaving, exit_on_failure(tmp_path):
        raise failure

    printed = capsys.readouterr()
    assert leaving.value.code == code
    assert (printed.out, printed.err) == (f"{tmp_path}\n", line)
```

### Content assertions

- `grep -n "^async def follow_run(" src/substrate/cli/utils.py`
- `grep -n "^def exit_on_failure(record_root: Path) -> Iterator\[None\]:" src/substrate/cli/utils.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_utils.py tests/cli/test_command_line.py` returns 0

## observation contract

### Expected log substrings

- For a followed run of one `Note`: a line with `Note` and `text=tides`, and no `substrate.` line unless `lifecycle` is true.
- For a locked record: `[lock] ...` on stderr, the record root on stdout, exit 65.

## rules

- 12: `run.py` and `resume.py` hold the same four `except` blocks, the same status table and the same three options, and change for the same reason. They are written once. `attach`, `describe_error`, `is_reserved` and `format_event_line` are used.
- 14: a run is followed by one function; whether to follow is the caller's question.
- 19: each error is caught by its class, where it becomes an exit code; any other passes.
- 20: `follow_run` starts the run's task, waits for it, and cancels it if it must leave first.

## done criteria

The two commands that run a topology can share one way to follow it and one way to fail.

## notes

**Why no `TaskGroup`.** A group raises what its tasks raise inside an `ExceptionGroup`, and the commands choose an exit code by the class of the error. The task has one owner all the same: the function that creates it ends only when it has ended.

**Why one loop.** Today two tasks run: the topology, and a printer that is cancelled and then printed after. Here the function itself prints between waits of 0.02 seconds, the period the printer had, and stops waiting the moment the run is done. It prints once more when the run's task has ended, however it ended, so an interrupt loses no event that is in the record.

**An error with its cause.** `exit_on_failure` prints an error with `describe_error`, which adds `; caused by ...` when the error has a cause. The two commands print the class and the message alone today. Cards 045 and 046 bring the change to them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
