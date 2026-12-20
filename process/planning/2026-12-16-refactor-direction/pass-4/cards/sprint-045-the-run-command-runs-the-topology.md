---
id: 045
status: pending
phase: 4
pass_kind: functional
---

# Sprint 045 — `substrate run` runs the Topology

## scope

`cli/run.py` calls `topology.run(...)` in place of the deprecated `Runtime`, and takes loading, following and failing from `cli/utils.py`. It holds no `Any` in a signature and no positional boolean. `tests/cli/test_run.py` covers a locked record, with and without `--tail`, and an attribute that is no Topology.

## prerequisites

- 043 (gives the shared pieces), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/run.py`
- `src/substrate/cli/utils.py`
- `src/substrate/topology/topology.py`
- `src/substrate/topology/runtime.py`, `RunOptions`
- `src/substrate/record/locking.py`

## signal contract

### Emits

- every lifecycle kind, as `Topology.run` does; no kind and no field is added

### Consumes

- the files under `context_files`

### Invariants

- The exit codes stay as they are, and so do the lines on stderr, but for the three the notes name.
- The record root is on stdout at every exit the command's help names.

## artifact contract

### Files created

- `tests/cli/test_run.py`

### Files modified

- `src/substrate/cli/run.py`

### Edits

**`src/substrate/cli/run.py`**, lines 7–126, the rest of the file. Old:

```python
import asyncio
import sys
import uuid
from pathlib import Path
from typing import Any

import click

from substrate.event.kinds import RESERVED_PREFIX
from substrate.exceptions import BusLockedError, RegistrationError, UnsupportedPlatformError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime

from . import main
from .utils import (
    EXIT_CONFIG,
    EXIT_FAILED,
    EXIT_LOCKED,
    EXIT_OK,
    EXIT_PAUSED,
    EXIT_SIGINT,
    FAILURE_KINDS,
    _drive_maybe_tailing,
    _err,
    _load_attr,
)


def _failure_summary(root: Path) -> tuple[dict[str, int], int]:
    counts: dict[str, int] = {}
    for env in read_record(root):
        kind = str(env.get("kind", ""))
        if kind in FAILURE_KINDS:
            short = kind.removeprefix(RESERVED_PREFIX)
            counts[short] = counts.get(short, 0) + 1
    return counts, sum(counts.values())


async def _run_maybe_tailing(
    rt: Any, topology: Any, record_root: Path, tail_live: bool, verbose: bool
) -> Any:
    return await _drive_maybe_tailing(rt.run(topology), record_root, tail_live, verbose)


@main.command()
@click.option(
    "--topology-module",
    "topology_module",
    help="path/to/module.py:attribute — EXECUTES that module as code with your privileges "
    "(no sandbox); only point it at code you trust",
)
@click.option("--root", "root", default=None, help="record root (default: ./runs/<run-id>)")
@click.option("--persistent", is_flag=True, help="persistent-bus mode (exclusive lock)")
@click.option("--writer-stats", is_flag=True, help="emit the off-bus writer_stats sidecar")
@click.option("--diagnostics", is_flag=True, help="emit the off-bus diagnostics sidecar")
@click.option(
    "--tail", "tail_live", is_flag=True, help="stream events to stderr while the run progresses"
)
@click.option(
    "--verbose", is_flag=True, help="with --tail, also stream substrate.* lifecycle events"
)
@click.option(
    "--strict", is_flag=True, help="exit nonzero if any Producer/input/predicate failure occurred"
)
def run(
    topology_module: str | None,
    root: str | None,
    persistent: bool,
    writer_stats: bool,
    diagnostics: bool,
    tail_live: bool,
    verbose: bool,
    strict: bool,
) -> None:
    """Run a topology to a run record (F-CLI-1). Prints the record root to stdout on every
    exit. Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT.

    --tail streams events to stderr as the run progresses (default: application events
    only; add --verbose for substrate.* lifecycle events too) over the read-only attach
    follower (F-PERS-4) — the run record is the source of truth, never the runtime's
    internals."""
    spec = topology_module
    if not spec:
        _err.print("[config] --topology-module is required")
        sys.exit(EXIT_CONFIG)
    record_root = Path(root) if root else Path("runs") / str(uuid.uuid4())
    try:
        topology = _load_attr(spec)
    except click.ClickException as exc:
        _err.print(f"[config] {exc.message}")
        click.echo(str(record_root))
        sys.exit(EXIT_CONFIG)

    rt = Runtime(
        record_root, persistent=persistent, writer_stats=writer_stats, diagnostics=diagnostics
    )
    try:
        result = asyncio.run(_run_maybe_tailing(rt, topology, record_root, tail_live, verbose))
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
    fail_counts, fail_total = _failure_summary(record_root)
    if fail_total:
        summary = ", ".join(f"{n} {k}" for k, n in sorted(fail_counts.items()))
        _err.print(f"[{result.status}] {result.record_root}  WARNING: {summary} (read the record)")
        if strict and code == EXIT_OK:
            code = EXIT_FAILED
    else:
        _err.print(f"[{result.status}] {result.record_root}")
    sys.exit(code)
```

New:

```python
import asyncio
import sys
import uuid
from collections import Counter
from collections.abc import Iterable
from pathlib import Path
from typing import Any

import click

from substrate.event.kinds import RESERVED_PREFIX
from substrate.record.record_reader import read_record
from substrate.topology.run_result import RunResult

from .utils import (
    EXIT_CODES,
    EXIT_FAILED,
    EXIT_OK,
    FAILURE_KINDS,
    console,
    exit_on_failure,
    follow_run,
    load_topology,
    tail_option,
    topology_module_option,
    verbose_option,
)


def _count_failures(frames: Iterable[dict[str, Any]]) -> Counter[str]:
    return Counter(
        frame["kind"].removeprefix(RESERVED_PREFIX)
        for frame in frames
        if frame["kind"] in FAILURE_KINDS
    )


def _describe_outcome(result: RunResult, failures: Counter[str]) -> str:
    line = f"[{result.status}] {result.record_root}"
    if not failures:
        return line
    summary = ", ".join(f"{count} {kind}" for kind, count in sorted(failures.items()))
    return f"{line}  WARNING: {summary} (read the record)"


@click.command()
@topology_module_option
@click.option("--root", default=None, help="record root (default: ./runs/<run-id>)")
@click.option("--persistent", is_flag=True, help="persistent-bus mode (exclusive lock)")
@click.option("--writer-stats", is_flag=True, help="emit the off-bus writer_stats sidecar")
@click.option("--diagnostics", is_flag=True, help="emit the off-bus diagnostics sidecar")
@tail_option
@verbose_option
@click.option(
    "--strict", is_flag=True, help="exit nonzero if any Producer/input/predicate failure occurred"
)
def run(
    *,
    topology_module: str | None,
    root: str | None,
    persistent: bool,
    writer_stats: bool,
    diagnostics: bool,
    tail: bool,
    verbose: bool,
    strict: bool,
) -> None:
    """Run a topology into a run record, and print the record's root to stdout.

    Exit: 0 finalised, 1 failed, 2 paused, 64 config, 65 lock contention, 130 SIGINT.

    --tail streams the application's events to stderr as they are written to the record;
    --verbose adds the substrate.* lifecycle events."""
    record_root = Path(root) if root else Path("runs") / str(uuid.uuid4())
    with exit_on_failure(record_root):
        running = load_topology(topology_module).run(
            record_root, persistent=persistent, writer_stats=writer_stats, diagnostics=diagnostics
        )
        if tail:
            running = follow_run(running, record_root, lifecycle=verbose)
        result = asyncio.run(running)
    click.echo(result.record_root)
    failures = _count_failures(read_record(record_root))
    console.print(_describe_outcome(result, failures))
    code = EXIT_CODES[result.status]
    sys.exit(EXIT_FAILED if strict and failures and code == EXIT_OK else code)
```

**`tests/cli/test_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate run` refuses what it cannot run, with its exit code and record root."""

import time
from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate.cli import main
from substrate.cli.utils import EXIT_CONFIG, EXIT_LOCKED
from substrate.producer.producer import Producer
from substrate.record.locking import acquire_lock, release_lock
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
essay = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


@pytest.mark.parametrize("following", [[], ["--tail"]])
def test_a_locked_record_is_refused(tmp_path: Path, following: list[str]) -> None:
    lock = acquire_lock(tmp_path, start_time=time.time())
    arguments = ["--topology-module", f"{__file__}:essay", "--root", str(tmp_path), "--persistent"]

    result = CliRunner().invoke(main, ["run", *arguments, *following])
    release_lock(lock)

    assert result.exit_code == EXIT_LOCKED
    assert result.stdout == f"{tmp_path}\n"
    assert "[lock]" in result.stderr


def test_an_attribute_that_is_no_topology_is_refused(tmp_path: Path) -> None:
    result = CliRunner().invoke(
        main, ["run", "--topology-module", f"{__file__}:write", "--root", str(tmp_path)]
    )

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{tmp_path}\n"
    assert "is of type function, not a Topology" in result.stderr
```

### Content assertions

- `sh -c '! grep -nE "Runtime|from \. import main|_err\b|_load_attr" src/substrate/cli/run.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/run.py tests/cli/test_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/run.py tests/cli/test_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/run.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/examples/test_examples_through_the_command_line.py tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- A finished run: `[finalised] <root>` on stderr, `<root>` on stdout, exit 0.
- A run with a failed Producer: `WARNING: 1 ProducerFailed (read the record)`; with `--strict`, exit 1.
- A locked record: `[lock] persistent-bus root <root> is locked by another runtime`, exit 65.

### Expected runtime signals

- `substrate.RunStarted` first and `substrate.RunFinalised` last in the record of a finished run.

## rules

- 11, 14: the command names its steps: load, run, follow, report.
- 12: uses `Topology.run`, `collections.Counter`, and the shared pieces of `cli/utils.py`.
- 16: the status is a `RunStatus`, not a word compared in the command.
- 18: `_count_failures` and `_describe_outcome` take values and return values; the command reads and prints.

## done criteria

`substrate run` runs the Topology itself and says what it said before, but for the changes the notes name.

## notes

**Three small changes.**

- Without `--topology-module` the command now prints a record root too, as its help has always said it does.
- An attribute that is no Topology gives one `[config]` line and exit 64, where it gave a traceback.
- An error that has a cause is printed with it, because card 043 uses `describe_error`. For a Producer whose `state` raises `ValueError("no disk")`, the `[config]` line now ends with `; caused by ValueError: no disk`.

**`*` before the options.** click calls a command with every option and argument by name, so nothing changes for the user.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
