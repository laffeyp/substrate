---
id: 050
status: pending
phase: 4
pass_kind: functional
---

# Sprint 050 — `substrate replay` reports one verdict

## scope

`cli/replay.py` takes the levels from `ReplayLevel`, so the `type: ignore` goes, and prints a difference, the mismatches and a success in one function each. `tests/cli/test_replay.py` covers level 3a, met and refused, and `--diff`, which no test covers.

## prerequisites

- 043 (gives `console`), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/replay.md`
- `src/substrate/cli/replay.py`
- `src/substrate/cli/utils.py`
- `src/substrate/record/replay.py`

## signal contract

### Emits

- none — the command reads a record

### Consumes

- the files under `context_files`

### Invariants

- The lines and the exit codes stay as they are: 0 for a success, 1 for a failed, refused or deferred level.

## artifact contract

### Files created

- `tests/cli/test_replay.py`

### Files modified

- `src/substrate/cli/replay.py`

### Edits

**`src/substrate/cli/replay.py`**, lines 7–54, the rest of the file. Old:

```python
import sys

import click

from substrate.record.projections.divergence import first_divergence
from substrate.record.replay import replay as _replay

from . import main
from .utils import (
    EXIT_FAILED,
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--level", type=click.Choice(["1", "2", "3a", "3b"]), default="1")
@click.option("--diff", "diff_root", type=click.Path(exists=True), default=None)
def replay(root: str, level: str, diff_root: str | None) -> None:
    """Replay a record at an honesty tier (F-CLI-2). Exit 0 on success, non-zero on failure
    or on a refused/deferred tier."""
    if diff_root is not None:
        div = first_divergence(root, diff_root)
        if div is None:
            click.echo("equivalent under D-8 (no divergence)")
        else:
            click.echo(f"first divergence at index {div.index} (seq={div.seq})")
        return
    try:
        result = _replay(root, level=level)  # type: ignore[arg-type]
    except NotImplementedError as exc:
        _err.print(f"[deferred] {exc}")
        sys.exit(EXIT_FAILED)
    if result.mismatches:
        _err.print(f"[FAIL] level {level}: {len(result.mismatches)} input-hash mismatch(es)")
        for m in result.mismatches:
            _err.print(f"  seq={m.seq} trigger={m.trigger_id} recorded={m.recorded}")
        sys.exit(EXIT_FAILED)
    if level == "3a" and result.preconditions_ok is False:
        _err.print(f"[FAIL] Level 3(a) refused: {result.refusal_reason}")
        sys.exit(EXIT_FAILED)
    if level == "3a":
        click.echo("[OK] Level 3(a) preconditions verified (re-execution NOT performed).")
    else:
        click.echo(f"[OK] Level {level} replay successful.")
    click.echo(f"Frames replayed: {result.frame_count}")
    if level in ("2", "3a"):
        click.echo(f"Decisions verified: {result.decisions_verified} (all inputs verified by hash)")
```

New:

```python
import sys
from typing import get_args

import click

from substrate.record.projections.divergence import first_divergence
from substrate.record.replay import ReplayLevel, ReplayResult, replay as replay_record

from .utils import EXIT_FAILED, console


def _print_divergence(root: str, other_root: str) -> None:
    divergence = first_divergence(root, other_root)
    if divergence is None:
        click.echo("equivalent under D-8 (no divergence)")
    else:
        click.echo(f"first divergence at index {divergence.index} (seq={divergence.seq})")


def _print_mismatches(result: ReplayResult) -> None:
    count = len(result.mismatches)
    console.print(f"[FAIL] level {result.level}: {count} input-hash mismatch(es)")
    for mismatch in result.mismatches:
        console.print(
            f"  seq={mismatch.seq} trigger={mismatch.trigger_id} recorded={mismatch.recorded}"
        )


def _print_success(result: ReplayResult) -> None:
    if result.level == "3a":
        click.echo("[OK] Level 3(a) preconditions verified (re-execution NOT performed).")
    else:
        click.echo(f"[OK] Level {result.level} replay successful.")
    click.echo(f"Frames replayed: {result.frame_count}")
    if result.level != "1":
        click.echo(f"Decisions verified: {result.decisions_verified} (all inputs verified by hash)")


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--level", type=click.Choice(get_args(ReplayLevel)), default="1")
@click.option(
    "--diff",
    "other_root",
    type=click.Path(exists=True),
    default=None,
    help="the first event where another record differs",
)
def replay(*, root: str, level: ReplayLevel, other_root: str | None) -> None:
    """Check a record by replaying it.

    Level 1 counts its events; 2 also checks the hash of every input; 3a also checks that the
    run could be done again; 3b is deferred. Exit: 0 the level holds, 1 it fails, is refused or
    is deferred."""
    if other_root is not None:
        _print_divergence(root, other_root)
        return
    try:
        result = replay_record(root, level=level)
    except NotImplementedError as error:
        console.print(f"[deferred] {error}")
        sys.exit(EXIT_FAILED)
    if result.mismatches:
        _print_mismatches(result)
        sys.exit(EXIT_FAILED)
    if result.preconditions_ok is False:
        console.print(f"[FAIL] Level 3(a) refused: {result.refusal_reason}")
        sys.exit(EXIT_FAILED)
    _print_success(result)
```

**`tests/cli/test_replay.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verdicts of `substrate replay` at level 3a, and its comparison of two records."""

from pathlib import Path

from click.testing import CliRunner, Result
from msgspec import Struct

from substrate.cli import main
from substrate.cli.utils import EXIT_FAILED, EXIT_OK
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_STEADY_WRITER = Producer(write, (Note,), deterministic=True)


def _essay(writer: Producer, topic: str) -> Topology:
    return Topology(producers=(writer,), initial=(Initial(writer, topic),))


def _replay(root: Path, *options: str) -> Result:
    return CliRunner().invoke(main, ["replay", str(root), *options])


async def test_level_3a_holds_for_a_deterministic_run(tmp_path: Path) -> None:
    await _essay(_STEADY_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3a")

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 3(a) preconditions verified" in result.stdout
    assert "Decisions verified: 1" in result.stdout


async def test_level_3a_is_refused_for_a_run_that_may_vary(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path)

    result = _replay(tmp_path, "--level", "3a")

    assert result.exit_code == EXIT_FAILED
    assert "refused: non-deterministic Producer kinds present: ['write']" in result.stderr


async def test_replay_names_the_first_event_where_two_records_differ(tmp_path: Path) -> None:
    await _essay(_WRITER, "tides").run(tmp_path / "one")
    await _essay(_WRITER, "rivers").run(tmp_path / "other")

    result = _replay(tmp_path / "one", "--diff", str(tmp_path / "other"))

    assert result.exit_code == EXIT_OK
    assert "first divergence at index 1" in result.stdout
```

### Content assertions

- `sh -c '! grep -nE "type: ignore|from \. import main|_err\.print" src/substrate/cli/replay.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/replay.py tests/cli/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/replay.py tests/cli/test_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- Level 2: `[OK] Level 2 replay successful.`, `Frames replayed: N`, `Decisions verified: N (all inputs verified by hash)`.
- Level 3b: `[deferred] ...`, exit 1.

## rules

- 12, 16: the levels are written once, in `ReplayLevel`; `typing.get_args` gives them to click.
- 14: each function prints one thing, and the bad cases leave first.

## done criteria

`substrate replay` prints what it printed, and the type checker reads its level.

## notes

Only level 3a sets `preconditions_ok`, so the command no longer asks for the level beside it. Level 3b never returns a result, so a success that is not level 1 is level 2 or 3a.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
