---
id: 049
status: pending
phase: 4
pass_kind: functional
---

# Sprint 049 — each query of `substrate inspect` is a function

## scope

`cli/inspect.py` holds one function for each of its five queries, and the command chooses among them. The two errors a query raises are caught once, for all five, so `--between 5 2` gives one `[config]` line and not a traceback. `tests/cli/test_inspect.py` covers that, `--ancestry` and `--diff`.

## prerequisites

- 042 (gives `format_event_line`), 043 (gives `console`), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/product_spec/draft8.md`, F-OBS-4
- `src/substrate/cli/inspect.py`
- `src/substrate/cli/utils.py`
- `src/substrate/record/projections/provenance.py`
- `src/substrate/record/projections/divergence.py`

## signal contract

### Emits

- none — the command reads a record

### Consumes

- the files under `context_files`

### Invariants

- The lines of each query stay as they are, and so does the order in which the options win: `--diff`, `--ancestry`, `--why`, `--between`, `--seq`.
- A damaged record gives one line of error and exit 1.

## artifact contract

### Files created

- `tests/cli/test_inspect.py`

### Files modified

- `src/substrate/cli/inspect.py`

### Edits

**`src/substrate/cli/inspect.py`**, lines 7–91, the rest of the file. Old:

```python
import sys

import click

from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from substrate.record.record_reader import read_record
from substrate.record.projections.provenance import (
    decisions_between,
    explain_producer,
    trace_ancestry,
)
from substrate.record.projections.divergence import first_divergence

from . import main
from .utils import (
    EXIT_CONFIG,
    _err,
    _format_event_line,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--producer", "producer", default=None, help="a producer ref kind[instance]")
@click.option("--why", is_flag=True, help="proximate cause (one firing / RunStarted)")
@click.option("--ancestry", is_flag=True, help="full causal chain to RunStarted")
@click.option("--seq", "seq", type=int, default=None, help="the event at seq N")
@click.option("--between", "between", nargs=2, type=int, default=None, help="substrate.* in [A,B]")
@click.option("--diff", "diff_root", type=click.Path(exists=True), default=None)
def inspect(
    root: str,
    producer: str | None,
    why: bool,
    ancestry: bool,
    seq: int | None,
    between: tuple[int, int] | None,
    diff_root: str | None,
) -> None:
    """Deterministic queries over a record (design §5.3). Every output cites seq numbers."""
    if diff_root is not None:
        div = first_divergence(root, diff_root)
        if div is None:
            click.echo("equivalent under D-8 (no divergence)")
        else:
            click.echo(f"first divergence at index {div.index} (seq={div.seq}):")
            click.echo(f"  a: kind={div.kind_a} hash={div.hash_a}")
            click.echo(f"  b: kind={div.kind_b} hash={div.hash_b}")
        return
    if producer is not None and ancestry:
        try:
            chain = list(trace_ancestry(root, producer))
        except (ProducerNotFoundError, SequenceOutOfRangeError) as exc:
            _err.print(f"[config] {exc}")
            sys.exit(EXIT_CONFIG)
        for exp in chain:
            click.echo(
                f"{exp.kind}[{exp.instance}]  caused_by {exp.cause} at seq={exp.at_seq}"
                + (f" (trigger={exp.trigger_id})" if exp.trigger_id else "")
            )
        return
    if producer is not None and why:
        try:
            exp = explain_producer(root, producer)
        except (ProducerNotFoundError, SequenceOutOfRangeError) as exc:
            _err.print(f"[config] {exc}")
            sys.exit(EXIT_CONFIG)
        click.echo(f"producer={exp.kind}[{exp.instance}]")
        click.echo(f"parent={exp.parent}")
        click.echo("caused_by:")
        click.echo(f"  seq={exp.at_seq}  {exp.cause}")
        click.echo(f"    trigger={exp.trigger_id}")
        click.echo(f"    firing_key={exp.firing_key}")
        click.echo(f"    input_sha256={exp.input_sha256}")
        return
    if between is not None:
        for ev in decisions_between(root, between[0], between[1]):
            click.echo(f"seq={ev.seq:<5} {ev.kind}")
        return
    if seq is not None:
        for env in read_record(root):
            if int(env.get("seq", -1)) == seq:
                click.echo(_format_event_line(env))
                return
        raise click.ClickException(f"no event at seq {seq}")
    raise click.ClickException("inspect needs one of --why/--ancestry/--seq/--between/--diff")
```

New:

```python
import sys

import click
import msgspec

from substrate.event import Event
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from substrate.record.projections.divergence import first_divergence
from substrate.record.projections.provenance import (
    decisions_between,
    explain_producer,
    trace_ancestry,
)
from substrate.record.record_reader import read_record

from .utils import EXIT_CONFIG, console, format_event_line


def _print_divergence(root: str, other_root: str) -> None:
    divergence = first_divergence(root, other_root)
    if divergence is None:
        click.echo("equivalent under D-8 (no divergence)")
        return
    click.echo(f"first divergence at index {divergence.index} (seq={divergence.seq}):")
    click.echo(f"  a: kind={divergence.kind_a} hash={divergence.hash_a}")
    click.echo(f"  b: kind={divergence.kind_b} hash={divergence.hash_b}")


def _print_ancestry(root: str, producer: str) -> None:
    for step in trace_ancestry(root, producer):
        trigger = f" (trigger={step.trigger_id})" if step.trigger_id else ""
        click.echo(
            f"{step.kind}[{step.instance}]  caused_by {step.cause} at seq={step.at_seq}{trigger}"
        )


def _print_cause(root: str, producer: str) -> None:
    explanation = explain_producer(root, producer)
    click.echo(f"producer={explanation.kind}[{explanation.instance}]")
    click.echo(f"parent={explanation.parent}")
    click.echo("caused_by:")
    click.echo(f"  seq={explanation.at_seq}  {explanation.cause}")
    click.echo(f"    trigger={explanation.trigger_id}")
    click.echo(f"    firing_key={explanation.firing_key}")
    click.echo(f"    input_sha256={explanation.input_sha256}")


def _print_decisions(root: str, first: int, last: int) -> None:
    for event in decisions_between(root, first, last):
        click.echo(f"seq={event.seq:<5} {event.kind}")


def _print_event(root: str, seq: int) -> None:
    frame = next((frame for frame in read_record(root) if frame["seq"] == seq), None)
    if frame is None:
        raise click.ClickException(f"no event at seq {seq}")
    click.echo(format_event_line(msgspec.convert(frame, Event)))


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--producer", default=None, help="a producer ref kind[instance]")
@click.option("--why", is_flag=True, help="proximate cause (one firing / RunStarted)")
@click.option("--ancestry", is_flag=True, help="full causal chain to RunStarted")
@click.option("--seq", type=int, default=None, help="the event at seq N")
@click.option("--between", nargs=2, type=int, default=None, help="substrate.* in [A,B]")
@click.option(
    "--diff",
    "other_root",
    type=click.Path(exists=True),
    default=None,
    help="the first event where another record differs",
)
def inspect(
    *,
    root: str,
    producer: str | None,
    why: bool,
    ancestry: bool,
    seq: int | None,
    between: tuple[int, int] | None,
    other_root: str | None,
) -> None:
    """Ask a record one question: what caused a Producer, what happened at a seq or between two,
    or where another record differs. Every answer cites seq numbers."""
    try:
        if other_root is not None:
            _print_divergence(root, other_root)
        elif producer is not None and ancestry:
            _print_ancestry(root, producer)
        elif producer is not None and why:
            _print_cause(root, producer)
        elif between is not None:
            _print_decisions(root, *between)
        elif seq is not None:
            _print_event(root, seq)
        else:
            raise click.ClickException(
                "inspect needs one of --why/--ancestry/--seq/--between/--diff"
            )
    except (ProducerNotFoundError, SequenceOutOfRangeError) as error:
        console.print(f"[config] {error}")
        sys.exit(EXIT_CONFIG)
```

**`tests/cli/test_inspect.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate inspect` answers about causes, a range of events and another record."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate.cli import main
from substrate.cli.utils import EXIT_CONFIG, EXIT_OK
from substrate.event.kinds import PRODUCER_STARTED
from substrate.producer.producer import Producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))


def _essay(topic: str) -> Topology:
    return Topology(producers=(_WRITER,), initial=(Initial(_WRITER, topic),))


@pytest.fixture
async def record(tmp_path: Path) -> Path:
    root = tmp_path / "record"
    await _essay("tides").run(root)
    return root


def test_the_ancestry_of_an_initial_producer_ends_at_the_start_of_the_run(record: Path) -> None:
    started = next(frame for frame in read_record(record) if frame["kind"] == PRODUCER_STARTED)
    instance = started["payload"]["producer"]["instance"]

    result = CliRunner().invoke(
        main, ["inspect", str(record), "--producer", f"write[{instance}]", "--ancestry"]
    )

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith(f"write[{instance}]  caused_by RunStarted at seq=")


def test_a_range_that_runs_backward_is_refused_in_one_line(record: Path) -> None:
    result = CliRunner().invoke(main, ["inspect", str(record), "--between", "5", "2"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr == "[config] decisions_between: a=5 > b=2\n"


async def test_the_first_event_where_two_records_differ_is_named(
    record: Path, tmp_path: Path
) -> None:
    other = tmp_path / "other"
    await _essay("rivers").run(other)

    same = CliRunner().invoke(main, ["inspect", str(record), "--diff", str(record)])
    different = CliRunner().invoke(main, ["inspect", str(record), "--diff", str(other)])

    assert "no divergence" in same.stdout
    assert "first divergence at index 1" in different.stdout
```

### Content assertions

- `sh -c '! grep -nE "from \. import main|_format_event_line|_err\b|\.get\(" src/substrate/cli/inspect.py'`
- `sh -c 'test "$(grep -c "except (ProducerNotFoundError" src/substrate/cli/inspect.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/inspect.py tests/cli/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/inspect.py tests/cli/test_inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/inspect.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `--between 5 2`: `[config] decisions_between: a=5 > b=2`, exit 64.
- `--producer judge --why`, for no such Producer: one `[config]` line, exit 64, as today.

## rules

- 12: uses the projections of the record as they are, and `format_event_line`.
- 14: one function answers one question; the command only chooses.
- 19: the errors are caught where the user is told, once.

## done criteria

Every query of `substrate inspect` answers as before, and none ends in a traceback for a range given backward.

## notes

`replay --diff` prints the first line of `_print_divergence` without its colon and stops there. The two commands say different things about a difference, so each keeps its own.

The test of the two records expects index 1: the first event, `substrate.RunStarted`, is the same for both, and the second, `substrate.TriggerFired`, holds the input.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
