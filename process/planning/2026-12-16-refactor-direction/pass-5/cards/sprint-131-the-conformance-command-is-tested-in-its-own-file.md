---
id: 131
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 131 — the command `conformance` is tested in its own file

## scope

The two tests of `substrate conformance` in `tests/substrate_command_line/test_command_line.py` move to a new `test_conformance.py`, which also compares the two lines the command ends with.

## prerequisites

- 117 (changes the command)
- 130 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_command_line.py`, as card 130 leaves it
- `src/substrate_command_line/conformance.py`, as card 117 leaves it

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the two tests is made in the new file.

## artifact contract

### Files created

- `tests/substrate_command_line/test_conformance.py`

### Files modified

- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. Lines 315–332 go, from `def test_conformance_runs_the_suite_and_surfaces_deferred_distinctly` to the end of `test_conformance_with_perf_fails_honestly_if_floor_unmet`, with the two empty lines after them. So does the name `EXIT_FAILED` of the import, as card 127 leaves it. Old:

```python
from substrate_command_line.utils import EXIT_FAILED, EXIT_OK
```

New:

```python
from substrate_command_line.utils import EXIT_OK
```

**`tests/substrate_command_line/test_conformance.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate conformance` prints for a check that passes, waits, is skipped or fails."""

from click.testing import CliRunner

from substrate_command_line import main
from substrate_command_line.utils import EXIT_FAILED, EXIT_OK


def test_a_deferred_and_a_skipped_check_are_told_from_a_pass() -> None:
    result = CliRunner().invoke(main, ["conformance", "--no-perf"])

    lines = [line.strip() for line in result.stdout.splitlines()]
    assert result.exit_code == EXIT_OK, result.output
    assert len([line for line in lines if line.endswith("... PASS")]) == 15
    assert "[06/17] Replay round-trip                ... DEFERRED (spec-amended A1.1)" in lines
    assert (
        "[15/17] Performance floor (N-PERF-1)     ... SKIPPED (--no-perf; not spec-amended)"
        in lines
    )
    assert lines[-1] == "15 passed, 0 failed, 1 deferred, 1 skipped. No check FAILED."
    assert "1 check(s) DEFERRED" in result.stderr
    assert "1 check(s) SKIPPED" in result.stderr


def test_the_measured_rate_is_printed_whether_or_not_it_meets_the_floor() -> None:
    result = CliRunner().invoke(main, ["conformance"])

    assert "appends/sec" in result.stderr
    assert result.exit_code in (EXIT_OK, EXIT_FAILED)
```

### Content assertions

- `sh -c '! grep -n "def test_conformance" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_conformance.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_conformance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_conformance.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_conformance.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check. They run the command with and without its probe.

## rules

- 10: a file is named for the command it tests. `tests/substrate_testing/conformance/test_conformance.py` tests the suite itself.
- 21: the lines are compared as a person reads them.

## done criteria

The printed text of the command is held by a test.

## notes

The second test takes either exit code, as the old one did, because the floor depends on the machine.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
