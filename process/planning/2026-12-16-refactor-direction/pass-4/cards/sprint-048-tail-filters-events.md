---
id: 048
status: pending
phase: 4
pass_kind: functional
---

# Sprint 048 — `substrate tail` filters Events

## scope

`cli/tail.py` is cut into the source of the frames, the filter and the form of a line, each a function outside the command. The filter reads an `Event`. `tests/cli/test_tail.py` covers `--producer`, `--since` and `--follow --until-finalised`, which no test covers.

## prerequisites

- 042 (gives `producer_label` and `format_event_line`), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/product_spec/draft8.md`, F-CLI-5
- `src/substrate/cli/tail.py`
- `src/substrate/cli/utils.py`
- `src/substrate/record/live.py`

## signal contract

### Emits

- none — the command reads a record

### Consumes

- the files under `context_files`

### Invariants

- Each filter narrows the others.
- `--format jsonl` prints a frame as it was written, with its keys sorted.

## artifact contract

### Files created

- `tests/cli/test_tail.py`

### Files modified

- `src/substrate/cli/tail.py`

### Edits

**`src/substrate/cli/tail.py`**, lines 7–87, the rest of the file. Old:

```python
import json
import sys
from typing import Any

import click

from substrate.event.kinds import RUN_FINALISED
from substrate.record.live import attach
from substrate.record.record_reader import read_record

from . import main
from .utils import (
    EXIT_SIGINT,
    _format_event_line,
    _producer_label,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--kind", "kinds", default=None, help="comma-separated kinds (AND with others)")
@click.option("--producer", "producer", default=None, help="producer kind prefix or full reference")
@click.option("--since", "since", type=int, default=None, help="only seq >= this")
@click.option("--format", "fmt", type=click.Choice(["aligned", "jsonl"]), default="aligned")
@click.option("--follow/--no-follow", default=False, help="stay attached past current end")
@click.option(
    "--until-finalised",
    "until_finalised",
    is_flag=True,
    default=False,
    help="with --follow, stop after the next RunFinalised",
)
def tail(
    root: str,
    kinds: str | None,
    producer: str | None,
    since: int | None,
    fmt: str,
    follow: bool,
    until_finalised: bool,
) -> None:
    """Stream events from a live or closed record (F-CLI-5). Filters compose with AND."""
    kind_set = set(kinds.split(",")) if kinds else None

    def _passes(envelope: dict[str, Any]) -> bool:
        if kind_set is not None and str(envelope.get("kind")) not in kind_set:
            return False
        if since is not None and int(envelope.get("seq", -1)) < since:
            return False
        if producer is not None:
            reference = envelope.get("producer")
            if not isinstance(reference, dict):
                return False
            label = _producer_label(reference)
            kind = str(reference.get("kind", ""))
            if not (label == producer or kind == producer or kind.startswith(producer)):
                return False
        return True

    def _emit(envelope: dict[str, Any]) -> None:
        if not _passes(envelope):
            return
        if fmt == "jsonl":
            click.echo(json.dumps(envelope, sort_keys=True, separators=(",", ":")))
        else:
            click.echo(_format_event_line(envelope))

    if follow:
        live = attach(root)
        try:
            for envelope in live.follow(
                until=(lambda envelope: envelope.get("kind") == RUN_FINALISED)
                if until_finalised
                else None
            ):
                _emit(envelope)
        except KeyboardInterrupt:
            sys.exit(EXIT_SIGINT)
    else:
        for envelope in read_record(root):
            _emit(envelope)
```

New:

```python
import json
import sys
from collections.abc import Callable, Iterator
from typing import Any

import click
import msgspec

from substrate.event import Event, ProducerRef
from substrate.event.kinds import RUN_FINALISED
from substrate.record.live import attach
from substrate.record.record_reader import read_record

from .utils import EXIT_SIGINT, format_event_line, producer_label


def _aligned_line(frame: dict[str, Any]) -> str:
    return format_event_line(msgspec.convert(frame, Event))


def _json_line(frame: dict[str, Any]) -> str:
    return json.dumps(frame, sort_keys=True, separators=(",", ":"))


_LINE_FORMATS: dict[str, Callable[[dict[str, Any]], str]] = {
    "aligned": _aligned_line,
    "jsonl": _json_line,
}


def _is_run_finalised(frame: dict[str, Any]) -> bool:
    return bool(frame["kind"] == RUN_FINALISED)


def _read_frames(root: str, *, follow: bool, until_finalised: bool) -> Iterator[dict[str, Any]]:
    if not follow:
        return read_record(root)
    return attach(root).follow(until=_is_run_finalised if until_finalised else None)


def _is_from(producer: ProducerRef | None, wanted: str) -> bool:
    return producer is not None and (
        producer.kind.startswith(wanted) or producer_label(producer) == wanted
    )


def _is_wanted(
    event: Event, kinds: frozenset[str] | None, producer: str | None, since: int | None
) -> bool:
    if kinds is not None and event.kind not in kinds:
        return False
    if since is not None and event.seq < since:
        return False
    return producer is None or _is_from(event.producer, producer)


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option("--kind", "kinds", default=None, help="comma-separated kinds (AND with others)")
@click.option("--producer", default=None, help="producer kind prefix or full reference")
@click.option("--since", type=int, default=None, help="only seq >= this")
@click.option("--format", "line_format", type=click.Choice(list(_LINE_FORMATS)), default="aligned")
@click.option("--follow/--no-follow", default=False, help="stay attached past current end")
@click.option(
    "--until-finalised", is_flag=True, help="with --follow, stop after the next RunFinalised"
)
def tail(
    *,
    root: str,
    kinds: str | None,
    producer: str | None,
    since: int | None,
    line_format: str,
    follow: bool,
    until_finalised: bool,
) -> None:
    """Print the events of a live or closed record. An event is printed if every filter takes it."""
    wanted_kinds = frozenset(kinds.split(",")) if kinds else None
    try:
        for frame in _read_frames(root, follow=follow, until_finalised=until_finalised):
            if _is_wanted(msgspec.convert(frame, Event), wanted_kinds, producer, since):
                click.echo(_LINE_FORMATS[line_format](frame))
    except KeyboardInterrupt:
        sys.exit(EXIT_SIGINT)
```

**`tests/cli/test_tail.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests which events `substrate tail` prints, by Producer and by seq, and that it can follow."""

import json
from pathlib import Path

import pytest
from click.testing import CliRunner
from msgspec import Struct

from substrate.cli import main
from substrate.event.kinds import RUN_FINALISED
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


async def review(topic):
    yield Note(text=f"more on {topic}")


_WRITER = Producer(write, (Note,))
_REVIEWER = Producer(review, (Note,))
_ESSAY = Topology(
    producers=(_WRITER, _REVIEWER),
    initial=(Initial(_WRITER, "tides"), Initial(_REVIEWER, "tides")),
)


@pytest.fixture
async def record(tmp_path: Path) -> Path:
    await _ESSAY.run(tmp_path)
    return tmp_path


def _tail(record: Path, *options: str) -> list[dict]:
    result = CliRunner().invoke(main, ["tail", str(record), "--format", "jsonl", *options])
    assert result.exit_code == 0, result.output
    return [json.loads(line) for line in result.stdout.splitlines()]


def test_tail_prints_the_events_of_one_kind_of_producer(record: Path) -> None:
    frames = _tail(record, "--kind", "Note", "--producer", "writ")

    assert [frame["payload"]["text"] for frame in frames] == ["tides"]


def test_tail_prints_the_events_of_one_producer_by_its_reference(record: Path) -> None:
    producer = _tail(record, "--kind", "Note", "--producer", "review")[0]["producer"]
    reference = f"{producer['kind']}[{producer['instance']}]"

    frames = _tail(record, "--kind", "Note", "--producer", reference)

    assert [frame["payload"]["text"] for frame in frames] == ["more on tides"]


def test_tail_prints_the_events_from_a_seq_on(record: Path) -> None:
    last = _tail(record)[-1]["seq"]

    frames = _tail(record, "--since", str(last - 1))

    assert [frame["seq"] for frame in frames] == [last - 1, last]


def test_tail_follows_a_record_until_the_run_is_finalised(record: Path) -> None:
    frames = _tail(record, "--follow", "--until-finalised")

    assert frames == _tail(record)
    assert frames[-1]["kind"] == RUN_FINALISED
```

### Content assertions

- `sh -c '! grep -nE "from \. import main|_format_event_line|_producer_label|\.get\(" src/substrate/cli/tail.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/tail.py tests/cli/test_tail.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/tail.py tests/cli/test_tail.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/tail.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/examples/test_examples_through_the_command_line.py tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- `substrate tail <root>`: one line for each event, from `seq=0` and `substrate.RunStarted`, as today.

## rules

- 12: uses `Event`, `ProducerRef`, `read_record`, `attach` and the two functions of `cli/utils.py`.
- 13: the forms of a line are interchangeable, so they are a table of functions, and the choices of `--format` are its names.
- 14: reading, choosing and printing are separate functions, not two closures in a third.
- 16: the filter reads the fields of an `Event`; the question whether a frame has them goes.

## done criteria

`substrate tail` prints what it printed, and each of its filters has a test.

## notes

An interrupt now ends the command with 130 whether it follows the record or only reads it; a read that was interrupted gave click's `Aborted!` and 1.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
