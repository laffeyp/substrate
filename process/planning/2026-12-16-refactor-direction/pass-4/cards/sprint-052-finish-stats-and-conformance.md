---
id: 052
status: pending
phase: 4
pass_kind: functional
---

# Sprint 052 — finish `substrate stats` and `substrate conformance`

## scope

`cli/stats.py` and `cli/conformance.py` come to the form: each is a command of its own that does not import `main`, and uses `console`. `conformance` prints a check and the verdict in one function each, and takes the number of checks from the report.

## prerequisites

- 043 (gives `console`), 044 (registers the commands)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/stats.py`
- `src/substrate/cli/conformance.py`
- `src/substrate/cli/utils.py`
- `src/substrate/conformance/report.py`
- `src/substrate/conformance/result.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every line both commands print stays as it is. `docs/demo.md` quotes those of `conformance`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/stats.py`
- `src/substrate/cli/conformance.py`

### Edits

**`src/substrate/cli/stats.py`**, lines 7–33, the rest of the file. Old:

```python
from pathlib import Path

import click

from substrate.record.sidecar import read_sidecar

from . import main
from .utils import (
    _err,
)


@main.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--sidecar", type=click.Choice(["writer_stats", "diagnostics"]), default="writer_stats"
)
def stats(root: str, sidecar: str) -> None:
    """Read an off-bus sidecar (writer_stats / diagnostics) from a record (§6.4 / §3.8)."""
    path = Path(root) / "sidecar" / f"{sidecar}.jsonl"
    records = read_sidecar(path)
    if not records:
        _err.print(f"[empty] no {sidecar} sidecar at {path}")
        return
    click.echo(f"{sidecar}: {len(records)} record(s)")
    for r in records[-10:]:
        click.echo("  " + "  ".join(f"{k}={v}" for k, v in sorted(r.items())))
```

New:

```python
from pathlib import Path

import click

from substrate.record.sidecar import read_sidecar

from .utils import console

_SHOWN_RECORDS = 10


@click.command()
@click.argument("root", type=click.Path(exists=True))
@click.option(
    "--sidecar", type=click.Choice(["writer_stats", "diagnostics"]), default="writer_stats"
)
def stats(root: str, sidecar: str) -> None:
    """Print the last ten entries of a sidecar: what a run kept beside its record."""
    path = Path(root) / "sidecar" / f"{sidecar}.jsonl"
    records = read_sidecar(path)
    if not records:
        console.print(f"[empty] no {sidecar} sidecar at {path}")
        return
    click.echo(f"{sidecar}: {len(records)} record(s)")
    for record in records[-_SHOWN_RECORDS:]:
        click.echo("  " + "  ".join(f"{name}={value}" for name, value in sorted(record.items())))
```

**`src/substrate/cli/conformance.py`**, lines 7–62, the rest of the file. Old:

```python
import asyncio
import sys

import click

from substrate.conformance.report import run_conformance
from . import main
from .utils import (
    EXIT_FAILED,
    EXIT_OK,
    _err,
)


@main.command()
@click.option("--no-perf", is_flag=True, help="skip the perf-floor probe (check 15)")
def conformance(no_perf: bool) -> None:
    """Run the 17-check conformance suite — the v1.0 release gate (F-CLI-4, product §7).

    Each check prints PASS / FAIL / DEFERRED / SKIPPED, four DISTINCT states. DEFERRED
    (check 6, Level-3b byte-identity — spec amendment A1.1) is a ruled "not shippable in
    v1.0"; SKIPPED is a run-time skip (e.g. check 15 under --no-perf) and is NOT spec-amended.
    Neither prints green; neither is a pass. Exit: 0 iff no check FAILED, 1 if any FAILED.
    Run WITHOUT --no-perf in CI so the N-PERF-1 floor miss cannot be masked."""
    report = asyncio.run(run_conformance(include_perf=not no_perf))
    n = len(report.results)
    _err.print(f"Running {n} conformance checks (product §7)...")
    tags = {
        "PASS": "PASS",
        "FAIL": "FAIL",
        "DEFERRED": "DEFERRED (spec-amended A1.1)",
        "SKIPPED": "SKIPPED (--no-perf; not spec-amended)",
    }
    for r in report.results:
        click.echo(f"  [{r.number:02d}/17] {r.name:<32} ... {tags[r.status.value]}")
        if r.status.value != "PASS" or r.number == 15:
            _err.print(f"         {r.detail}")
    summary = (
        f"{report.passed} passed, {report.failed} failed, "
        f"{report.deferred} deferred, {report.skipped} skipped"
    )
    if report.all_non_failing:
        click.echo(f"\n{summary}. No check FAILED.")
        if report.deferred:
            _err.print(
                f"NOTE: {report.deferred} check(s) DEFERRED (spec-amended, A1.1) — distinct "
                f"from pass; v1.0 ships with these deferred. NOT a green pass."
            )
        if report.skipped:
            _err.print(
                f"NOTE: {report.skipped} check(s) SKIPPED on this invocation (e.g. --no-perf) "
                f"— run the default `substrate conformance` (no flags) to exercise them."
            )
        sys.exit(EXIT_OK)
    click.echo(f"\n{summary}. {report.failed} FAILED — release gate not met.")
    sys.exit(EXIT_FAILED)
```

New:

```python
import asyncio
import sys

import click

from substrate.conformance.report import run_conformance
from substrate.conformance.result import CheckResult, ConformanceReport, Status

from .utils import EXIT_FAILED, EXIT_OK, console

_PERFORMANCE_CHECK = 15

_LABELS: dict[Status, str] = {
    Status.PASS: "PASS",
    Status.FAIL: "FAIL",
    Status.DEFERRED: "DEFERRED (spec-amended A1.1)",
    Status.SKIPPED: "SKIPPED (--no-perf; not spec-amended)",
}


def _print_result(result: CheckResult, total: int) -> None:
    click.echo(f"  [{result.number:02d}/{total}] {result.name:<32} ... {_LABELS[result.status]}")
    if result.status is not Status.PASS or result.number == _PERFORMANCE_CHECK:
        console.print(f"         {result.detail}")


def _print_verdict(report: ConformanceReport) -> None:
    summary = (
        f"{report.passed} passed, {report.failed} failed, "
        f"{report.deferred} deferred, {report.skipped} skipped"
    )
    if report.failed:
        click.echo(f"\n{summary}. {report.failed} FAILED — release gate not met.")
        return
    click.echo(f"\n{summary}. No check FAILED.")
    if report.deferred:
        console.print(
            f"NOTE: {report.deferred} check(s) DEFERRED (spec-amended, A1.1) — distinct "
            f"from pass; v1.0 ships with these deferred. NOT a green pass."
        )
    if report.skipped:
        console.print(
            f"NOTE: {report.skipped} check(s) SKIPPED on this invocation (e.g. --no-perf) "
            f"— run the default `substrate conformance` (no flags) to exercise them."
        )


@click.command()
@click.option("--no-perf", is_flag=True, help="skip the perf-floor probe (check 15)")
def conformance(*, no_perf: bool) -> None:
    """Run the conformance checks, the gate of a release.

    Each check passes, fails, is deferred by the spec, or is skipped on this call. A deferred
    or skipped check is not a pass. Exit: 0 no check failed, 1 one did."""
    report = asyncio.run(run_conformance(include_perf=not no_perf))
    console.print(f"Running {len(report.results)} conformance checks (product §7)...")
    for result in report.results:
        _print_result(result, len(report.results))
    _print_verdict(report)
    sys.exit(EXIT_OK if report.all_non_failing else EXIT_FAILED)
```

### Content assertions

- `sh -c '! grep -nE "from \. import main|_err\.print|/17\]" src/substrate/cli/stats.py src/substrate/cli/conformance.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/stats.py src/substrate/cli/conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/stats.py src/substrate/cli/conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001 src/substrate/cli/stats.py src/substrate/cli/conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli/test_command_line.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no line the commands print for a record or a suite. Their help texts are shorter.

## rules

- 12: uses `CheckResult`, `ConformanceReport` and `Status`.
- 14: one function prints a check, one the verdict, and the command runs the suite.
- 16: the labels are keyed by `Status`, and the count of checks is the report's, not a 17 written out.

## done criteria

Both commands print what they printed, and neither imports its group.

## notes

`test_conformance_runs_the_suite_and_surfaces_deferred_distinctly` and `test_stats_reads_writer_stats_sidecar` in `tests/cli/test_command_line.py` cover the two.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
