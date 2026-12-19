---
id: 051
status: pending
phase: 4
pass_kind: functional
---

# Sprint 051 — `substrate narrate` tells a record or sums it up

## scope

`cli/narrate.py` holds one function that prints the story of a record and one that prints its summary; the command chooses. The first line of the summary is made by a function that takes the counts and returns the line.

## prerequisites

- 043 (gives `console`), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/narrate.py`
- `src/substrate/cli/utils.py`
- `src/substrate/record/projections/narration.py`
- `tests/cli/test_failure_surfacing.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every line the command prints stays as it is.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/narrate.py`

### Edits

**`src/substrate/cli/narrate.py`**, lines 7–80, the rest of the file. Old:

```python
import click

from substrate.record.record_reader import read_record
from substrate.record.projections.narration import narrate as _narrate, narration_summary

from . import main
from .utils import (
    FAILURE_KINDS,
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--lifecycle",
    is_flag=True,
    help="include the producer-lifecycle bracketing (Started/Completed/Injection) beats",
)
@click.option(
    "--summary",
    is_flag=True,
    help="emit a one-paragraph digest (counts + finalisation) instead of per-event prose",
)
def narrate(root: str, lifecycle: bool, summary: bool) -> None:
    """Narrate a record as a legible prose account — the plot of the run (Wave 14).

    A read-only projection over the log (no run, no network): the substrate.* causal beats
    in prose (a TriggerFired as "starts X", terminations, finalisation, and every authoring
    failure) interleaved with the application events (the work). Lifecycle bracketing is
    suppressed by default; --lifecycle restores the every-frame account. Every line cites a
    seq. --summary prints a digest instead."""
    if summary:
        s = narration_summary(read_record(root))
        fails = (
            s.producers_failed
            + s.input_build_failures
            + s.predicate_quarantines
            + s.invalid_emissions
        )
        if not s.finalised:
            head = "Run NOT finalised (incomplete record)"
        elif fails:
            head = f"Run finalised WITH {fails} FAILURE{'S' if fails != 1 else ''}"
        elif s.final_reason:
            head = f"Run finalised ({s.final_reason})"
        else:
            head = "Run finalised"
        click.echo(f"{head}: {s.total_events} events.")
        click.echo(
            f"  producers: {s.producers_started} started, {s.producers_completed} completed, "
            f"{s.producers_cancelled} cancelled, {s.producers_failed} failed"
        )
        if fails:
            click.echo(
                f"  failures: {s.producers_failed} ProducerFailed, "
                f"{s.input_build_failures} InputBuildFailed, "
                f"{s.predicate_quarantines} PredicateQuarantined, "
                f"{s.invalid_emissions} ProducerEmittedInvalidEvent (read the record)"
            )
        if s.application_events:
            work = ", ".join(f"{k}={n}" for k, n in sorted(s.application_events.items()))
            click.echo(f"  work: {work}")
        return
    fail_lines = 0
    for line in _narrate(read_record(root), lifecycle=lifecycle):
        click.echo(f"seq {line.seq:>5}  {line.text}")
        if line.kind in FAILURE_KINDS:
            fail_lines += 1
    if fail_lines:
        _err.print(
            f"[warning] {fail_lines} authoring failure(s) above "
            f"-- run `substrate narrate {root} --summary` for the tally"
        )
```

New:

```python
import click

from substrate.record.projections.narration import (
    NarrationSummary,
    narrate as narrate_record,
    narration_summary,
)
from substrate.record.record_reader import read_record

from .utils import FAILURE_KINDS, console


def _count_failures(summary: NarrationSummary) -> int:
    return (
        summary.producers_failed
        + summary.input_build_failures
        + summary.predicate_quarantines
        + summary.invalid_emissions
    )


def _headline(summary: NarrationSummary) -> str:
    failures = _count_failures(summary)
    if not summary.finalised:
        return "Run NOT finalised (incomplete record)"
    if failures:
        return f"Run finalised WITH {failures} FAILURE{'S' if failures != 1 else ''}"
    if summary.final_reason:
        return f"Run finalised ({summary.final_reason})"
    return "Run finalised"


def _print_summary(summary: NarrationSummary) -> None:
    click.echo(f"{_headline(summary)}: {summary.total_events} events.")
    click.echo(
        f"  producers: {summary.producers_started} started, "
        f"{summary.producers_completed} completed, "
        f"{summary.producers_cancelled} cancelled, {summary.producers_failed} failed"
    )
    if _count_failures(summary):
        click.echo(
            f"  failures: {summary.producers_failed} ProducerFailed, "
            f"{summary.input_build_failures} InputBuildFailed, "
            f"{summary.predicate_quarantines} PredicateQuarantined, "
            f"{summary.invalid_emissions} ProducerEmittedInvalidEvent (read the record)"
        )
    if summary.application_events:
        counts = sorted(summary.application_events.items())
        click.echo(f"  work: {', '.join(f'{kind}={count}' for kind, count in counts)}")


def _print_story(root: str, *, lifecycle: bool) -> None:
    failures = 0
    for line in narrate_record(read_record(root), lifecycle=lifecycle):
        click.echo(f"seq {line.seq:>5}  {line.text}")
        failures += line.kind in FAILURE_KINDS
    if failures:
        console.print(
            f"[warning] {failures} authoring failure(s) above "
            f"-- run `substrate narrate {root} --summary` for the tally"
        )


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--lifecycle",
    is_flag=True,
    help="also tell when each Producer started and completed, and each injection",
)
@click.option(
    "--summary", is_flag=True, help="print the counts and how the run ended, not each event"
)
def narrate(*, root: str, lifecycle: bool, summary: bool) -> None:
    """Tell a record in prose, one line for an event, each with its seq.

    The lines give the application's events, what started each Producer, every failure, and how
    the run ended."""
    if summary:
        _print_summary(narration_summary(read_record(root)))
    else:
        _print_story(root, lifecycle=lifecycle)
```

### Content assertions

- `sh -c '! grep -nE "from \. import main|_err\.print|Wave" src/substrate/cli/narrate.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_failure_surfacing.py tests/cli/test_damaged_record.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no line the command prints for a record. Its help text is shorter.

## rules

- 12: uses `narration_summary` and `narrate` of the record's projections.
- 14: telling and summing up are two jobs, and each has its function.
- 18: `_headline` and `_count_failures` take the counts and return a value.

## done criteria

The two things `substrate narrate` can print are two functions.

## notes

`tests/cli/test_failure_surfacing.py` covers both: the first line of the summary with and without a failure, and the warning under a story with one. No new test is needed.

The record is read with `read_record` and not by its path, as today: given the path, the projection would also fetch the payloads kept as blobs, and their lines would change.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
