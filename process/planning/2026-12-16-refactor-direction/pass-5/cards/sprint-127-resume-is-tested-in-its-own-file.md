---
id: 127
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 127 — `resume` is tested in its own file

## scope

The two tests of `substrate resume` in `tests/substrate_command_line/test_command_line.py` move to `test_resume.py`, which runs them on the pausing topology it already shares.

## prerequisites

- 113 (moves both files)
- 126 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_resume.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 126 leaves it
- `tests/support/pause_resume.py`
- `src/substrate_command_line/resume.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the two tests is made in `test_resume.py`.
- Both forms of `--input` are tested: a function that returns an `Initial`, and one that returns an event.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_resume.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`.

Lines 20–124 go, from `_PAUSE_RESUME_MODULE = """` to the end of `test_cli_resume_requires_input`. Two empty lines stay between the imports and `class CountReached`.

Lines 13–18, as card 126 leaves them. Old:

```python
from substrate_command_line.utils import (
    EXIT_FAILED,
    EXIT_OK,
    EXIT_PAUSED,
)
```

New:

```python
from substrate_command_line.utils import EXIT_FAILED, EXIT_OK
```

**`test_resume.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate resume` goes on with a paused run by what its input gives."""

from pathlib import Path

import pytest
from click.testing import CliRunner, Result

from substrate.event.kinds import RUN_FINALISED
from substrate.producer.input_producer import input_producer
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK, EXIT_PAUSED
from tests.support.pause_resume import ApprovalGranted, pause_resume_topology

_APPROVER = input_producer(ApprovalGranted)
stages = Topology(
    producers=(_APPROVER,),
    initial=pause_resume_topology.initial,
    termination=pause_resume_topology.termination,
    includes=(pause_resume_topology,),
)
no_function = "approval"


def approval() -> Initial[ApprovalGranted]:
    return Initial(_APPROVER, ApprovalGranted(approved=True))


def approval_event() -> ApprovalGranted:
    return ApprovalGranted(approved=True)


@pytest.fixture
def paused(tmp_path: Path) -> Path:
    arguments = ["--topology-module", f"{__file__}:stages", "--root", str(tmp_path)]
    result = CliRunner().invoke(main, ["run", *arguments, "--persistent"])
    assert result.exit_code == EXIT_PAUSED, result.output
    return tmp_path


def _resume(root: Path, *options: str) -> Result:
    arguments = [str(root), "--topology-module", f"{__file__}:stages"]
    return CliRunner().invoke(main, ["resume", *arguments, *options])


def _application_events(root: Path) -> list[tuple[str, object]]:
    return [
        (frame["kind"], frame["payload"])
        for frame in read_record(root)
        if not frame["kind"].startswith("substrate.")
    ]


@pytest.mark.parametrize("given", ["approval", "approval_event"])
def test_a_paused_run_goes_on_to_its_end_with_what_it_is_given(paused: Path, given: str) -> None:
    result = _resume(paused, "--input", f"{__file__}:{given}")

    frames = list(read_record(paused))
    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == f"{paused}\n"
    assert _application_events(paused) == [
        ("Stage1Done", {"value": 1}),
        ("ApprovalGranted", {"approved": True}),
        ("Stage2Done", {"value": 2}),
    ]
    assert frames[-1]["kind"] == RUN_FINALISED
    assert [frame["seq"] for frame in frames] == list(range(len(frames)))


def test_a_tailed_resume_prints_the_event_it_is_given(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:approval", "--tail")

    assert result.exit_code == EXIT_OK, result.output
    assert "approved=True" in result.stderr


def test_an_input_that_is_no_function_is_refused(paused: Path) -> None:
    result = _resume(paused, "--input", f"{__file__}:no_function")

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{paused}\n"
    assert "no_function is not a function" in result.stderr


def test_a_resume_without_an_input_is_refused(paused: Path) -> None:
    result = _resume(paused)

    assert result.exit_code != EXIT_OK
    assert "Missing option '--input'" in result.output
```

### Content assertions

- `sh -c '! grep -nE "resume\"?,? |PAUSE" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_resume.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_resume.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_resume.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_resume.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check. Each pauses a run and goes on with it through the command.

## rules

- 12: `tests/support/pause_resume.py` holds a pausing topology, and the old tests wrote out another as a text of 58 lines.
- 21: the pause is the setup, in a fixture, and each test resumes once.

## done criteria

Both forms of the input lead to the same events on the record.

## notes

`test_cli_resume_continues_paused_run` is the case `approval_event`, with its assertions on the kinds and on a `seq` without a hole; `test_cli_resume_requires_input` is the last test.

The event given by itself is the deprecated form, and its case goes with it in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
