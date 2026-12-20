---
id: 046
status: pending
phase: 4
pass_kind: functional
---

# Sprint 046 — `substrate resume` starts a Producer

## scope

The function that `substrate resume --input` names may return an `Initial`, and the command then goes on with the run through `topology.resume(root, initial)`. A function that returns an event, the deprecated form, works until pass 6. `cli/resume.py` takes loading, following and failing from `cli/utils.py`. `tests/cli/test_resume.py` covers the new form.

## prerequisites

- 041 (loads a module once), 043 (gives the shared pieces), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, "Public; added beside the old forms"
- `src/substrate/cli/resume.py`
- `src/substrate/cli/utils.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`
- `src/substrate/producer/input_producer.py`
- `tests/support/pause_resume.py`

## signal contract

### Emits

- every lifecycle kind, as `Topology.resume` does; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- A topology that declares `external` and a function that returns an event go on as today.
- The exit codes stay as they are, and so do the lines on stderr, but for those the notes name.

## artifact contract

### Files created

- `tests/cli/test_resume.py`

### Files modified

- `src/substrate/cli/resume.py`

### Edits

**`src/substrate/cli/resume.py`**, lines 7–114, the rest of the file. Old:

```python
import asyncio
import sys
from pathlib import Path
from typing import Any

import click

from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    _drive_maybe_tailing,
    _err,
    _load_attr,
)


async def _resume_maybe_tailing(
    rt: Any, topology: Any, resume_event: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(
        rt.resume(topology, resume_event=resume_event), record_root, tail_live, verbose
    )


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--topology-module",
    "topology_module",
    help="path/to/module.py:attribute — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
@click.option(
    "--input",
    "input_spec",
    required=True,
    help="resume event factory: path/to/module.py:func (zero-arg callable -> the external "
    "resume event Struct a resume Trigger subscribes to)",
)
@click.option(
    "--tail", "tail_live", is_flag=True, help="stream events to stderr while the run progresses"
)
@click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)
def resume(
    root: str,
    topology_module: str | None,
    input_spec: str,
    tail_live: bool,
    verbose: bool,
) -> None:
    """Resume a paused persistent-bus run (F-TERM-3 / F-CLI; design §6).

    Reattaches to the EXISTING record at <root> (re-acquires the exclusive lock, restores
    next_seq from the log tail, refolds the registered Views over the record), appends the
    external resume event so the resume Trigger fires the continuation Producer, and drives
    to the next terminal — appending on the SAME seq sequence as the paused run.

    The topology is re-resolved fresh (same factory the paused run used). Exit: 0 finalised,
    1 failed, 2 paused (paused again), 64 config, 65 lock contention, 130 SIGINT."""
    record_root = Path(root)
    spec = topology_module
    if not spec:
        _err.print("[config] --topology-module is required")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)
    try:
        topology = _load_attr(spec)
        event_factory = _load_attr(input_spec) if ":" in input_spec else None
        if event_factory is None:
            raise click.ClickException(
                f"--input must be a path/to/module.py:func reference, got {input_spec!r}"
            )
        resume_event = event_factory()
    except click.ClickException as exc:
        _err.print(f"[config] {exc.message}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)

    rt = Runtime(record_root, persistent=True)
    try:
        result = asyncio.run(
            _resume_maybe_tailing(rt, topology, resume_event, record_root, tail_live, verbose)
        )
    except KeyboardInterrupt:
        click.echo(str(record_root))
        sys.exit(EXIT_SIGINT)
    except BusLockedError as exc:
        _err.print(f"[lock] {exc}")
        click.echo(str(record_root))
        sys.exit(EXIT_LOCKED)
    except (RegistrationError, UnsupportedPlatformError) as exc:
        _err.print(f"[config] {type(exc).__name__}: {exc}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)
    click.echo(result.record_root)
    code = {"finalised": EXIT_OK, "failed": EXIT_FAILED, "paused": EXIT_PAUSED}[result.status]
    _err.print(f"[{result.status}] {result.record_root}")
    sys.exit(code)
```

New:

```python
import asyncio
import sys
from collections.abc import Coroutine
from pathlib import Path
from typing import Any

import click

from substrate.topology.run_result import RunResult
from substrate.topology.runtime import Runtime
from substrate.topology.topology import Initial, Topology

from .utils import (
    EXIT_CODES,
    console,
    exit_on_failure,
    follow_run,
    load_attribute,
    load_topology,
    tail_option,
    topology_module_option,
    verbose_option,
)


def _make_input(reference: str) -> object:
    factory = load_attribute(reference)
    if not callable(factory):
        raise click.ClickException(f"{reference} is not a function")
    return factory()


def _resume(topology: Topology, record_root: Path, given: object) -> Coroutine[Any, Any, RunResult]:
    if isinstance(given, Initial):
        return topology.resume(record_root, given)
    return Runtime(record_root, persistent=True).resume(topology, resume_event=given)


@click.command()
@click.argument("root", type=click.Path(exists=True))
@topology_module_option
@click.option(
    "--input",
    "input_reference",
    required=True,
    help="path/to/module.py:function, with no arguments: it returns the Initial to go on with, "
    "or, in the deprecated form, an external event",
)
@tail_option
@verbose_option
def resume(
    *, root: str, topology_module: str | None, input_reference: str, tail: bool, verbose: bool
) -> None:
    """Go on with a paused run, in the record it has at ROOT.

    The topology is the one the paused run used. The command takes the record's lock, folds the
    Views over the events already there, starts the Producer that --input gives, and writes on
    from the last seq until the run ends or pauses again.

    Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT."""
    record_root = Path(root)
    with exit_on_failure(record_root):
        topology = load_topology(topology_module)
        running = _resume(topology, record_root, _make_input(input_reference))
        if tail:
            running = follow_run(running, record_root, lifecycle=verbose)
        result = asyncio.run(running)
    click.echo(result.record_root)
    console.print(f"[{result.status}] {result.record_root}")
    sys.exit(EXIT_CODES[result.status])
```

**`tests/cli/test_resume.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate resume` goes on with a paused run by the Producer its input names."""

from pathlib import Path

from click.testing import CliRunner, Result

from substrate.cli import main
from substrate.cli.utils import EXIT_CONFIG, EXIT_OK, EXIT_PAUSED
from substrate.producer.input_producer import input_producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

_APPROVER = input_producer(ApprovalGranted)
stages = Topology(
    producers=(_APPROVER,),
    initial=pause_resume_topology.initial,
    termination=pause_resume_topology.termination,
    includes=(pause_resume_topology,),
)
no_function = "approval"


def approval() -> Initial:
    return Initial(_APPROVER, ApprovalGranted(approved=True))


def _pause(root: Path) -> Result:
    arguments = ["--topology-module", f"{__file__}:stages", "--root", str(root), "--persistent"]
    return CliRunner().invoke(main, ["run", *arguments])


def _resume(root: Path, given: str, *options: str) -> Result:
    arguments = ["--topology-module", f"{__file__}:stages", "--input", f"{__file__}:{given}"]
    return CliRunner().invoke(main, ["resume", str(root), *arguments, *options])


def test_a_paused_run_goes_on_with_the_producer_it_is_given(tmp_path: Path) -> None:
    paused = _pause(tmp_path)

    resumed = _resume(tmp_path, "approval", "--tail")

    application = [frame for frame in read_record(tmp_path) if frame["producer"] is not None]
    assert (paused.exit_code, resumed.exit_code) == (EXIT_PAUSED, EXIT_OK), resumed.output
    assert [(frame["kind"], frame["payload"]) for frame in application] == [
        ("Stage1Done", {"value": 1}),
        ("ApprovalGranted", {"approved": True}),
        ("Stage2Done", {"value": 2}),
    ]
    assert "approved=True" in resumed.stderr


def test_an_input_that_is_no_function_is_refused(tmp_path: Path) -> None:
    _pause(tmp_path)

    refused = _resume(tmp_path, "no_function")

    assert refused.exit_code == EXIT_CONFIG
    assert refused.stdout == f"{tmp_path}\n"
    assert "no_function is not a function" in refused.stderr
```

### Content assertions

- `sh -c '! grep -nE "runtime\.execution|from \. import main|_err\b|_load_attr" src/substrate/cli/resume.py'`
- `grep -n "topology.resume(record_root, given)" src/substrate/cli/resume.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/resume.py tests/cli/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/resume.py tests/cli/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `[paused] <root>` from the run, then `[finalised] <root>` from the resume.
- With `--tail`, a line with `ApprovalGranted` and `approved=True`.

### Expected runtime signals

- After `substrate.TerminationMatched` of the pause: `substrate.TriggerFired` for the input Producer, `ApprovalGranted` from it, `substrate.TriggerFired` for the second stage, `Stage2Done`, and `substrate.RunFinalised` last.

## rules

- 12: uses `Topology.resume`, `Initial` and `input_producer`, the shared pieces of `cli/utils.py`, and the pausing topology of `tests/support/`.
- 14: making the input and choosing how to go on are functions of their own.
- 16: the reference the user gives is checked where it enters.
- 21: the tests run the two commands and read the record.

## done criteria

A run that waits for an event from outside goes on, through the command line, by a Producer that emits it.

## notes

**Parallel change.** The plan removes the external-event path in pass 6, and with it the last line of `_resume`, the import of `Runtime` and the words "or, in the deprecated form, an external event". `test_cli_resume_continues_paused_run` in `tests/cli/test_command_line.py` still covers that form; pass 6 removes it with the form.

**The lines that change.** An attribute that is no Topology, or an `--input` that is no function, gives one `[config]` line and exit 64, where it gave a traceback. An `--input` without a colon is refused in the words `load_attribute` uses for every reference. An error that has a cause is printed with it, `; caused by ...`, because card 043 uses `describe_error`.

**The topology of the tests** is `pause_resume_topology` of `tests/support/pause_resume.py`, included, with an input Producer for the event it waits for. By itself it takes that event as `external`, the deprecated form, and no Producer of it can be handed to `Topology.resume`. `includes=` takes over the parts and not `initial` or `termination`, so the test hands those on.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
