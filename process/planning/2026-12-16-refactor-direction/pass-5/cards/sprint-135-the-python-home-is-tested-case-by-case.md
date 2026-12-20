---
id: 135
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 135 — the Python home is tested case by case, and a damaged record by one run

## scope

`tests/substrate_command_line/test_python_home.py` has a test for each thing its one test checked, with its import at the top. `test_damaged_record.py` makes its record with `topology.run()` in a fixture.

## prerequisites

- 113 (moves both files, and changes `tests/support/python_home.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_python_home.py`, as card 113 leaves it
- `tests/substrate_command_line/test_damaged_record.py`, as card 113 leaves it
- `tests/conftest.py`, the fixture `released`
- `tests/support/python_home.py` and `pause_resume.py`
- `src/substrate_command_line/interpreter.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of both files stays.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_python_home.py`
- `tests/substrate_command_line/test_damaged_record.py`

### Edits

**`test_python_home.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a released Python home leaves PYTHONHOME unset and the app interpreter keeps it."""

import os

from substrate_command_line.interpreter import OWN_PYTHONHOME, own_interpreter_env
from tests.support.python_home import BUNDLE


def test_the_release_moves_the_home_aside(released: None) -> None:
    assert "PYTHONHOME" not in os.environ
    assert os.environ[OWN_PYTHONHOME] == BUNDLE


def test_the_environment_of_the_own_interpreter_has_the_home_back(released: None) -> None:
    assert own_interpreter_env()["PYTHONHOME"] == BUNDLE


def test_a_home_that_is_set_is_not_replaced() -> None:
    environment = {"PYTHONHOME": "/x", OWN_PYTHONHOME: BUNDLE}

    assert own_interpreter_env(environment) == environment
```

**`test_damaged_record.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a command that reads a damaged record prints one error line and keeps its bytes."""

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.record.record_reader import hot_segment
from substrate_command_line import main
from tests.support.pause_resume import pause_resume_topology


@pytest.fixture
async def damaged(tmp_path: Path) -> Path:
    await pause_resume_topology.run(tmp_path, persistent=True)
    segment = hot_segment(tmp_path)
    assert segment is not None
    lines = segment.read_bytes().split(b"\n")
    third = bytearray(lines[2])
    third[len(third) // 2] ^= 1
    segment.write_bytes(b"\n".join([*lines[:2], bytes(third), *lines[3:]]))
    return segment


@pytest.mark.parametrize("command", [["tail"], ["narrate"], ["inspect", "--seq", "1"]])
def test_a_reading_command_reports_damage_in_one_line(damaged: Path, command: list[str]) -> None:
    before = damaged.read_bytes()

    result = CliRunner().invoke(main, [command[0], str(damaged.parent), *command[1:]])

    assert result.exit_code == 1
    assert "Error: damage in events-000001.open.jsonl at line 2" in result.output
    assert "expected seq 2" in result.output
    assert "Traceback" not in result.output
    assert damaged.read_bytes() == before
```

### Content assertions

- `sh -c '! grep -nE "Runtime|^    import " tests/substrate_command_line/test_damaged_record.py tests/substrate_command_line/test_python_home.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_python_home.py tests/substrate_command_line/test_damaged_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_python_home.py tests/substrate_command_line/test_damaged_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_python_home.py tests/substrate_command_line/test_damaged_record.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_python_home.py tests/substrate_command_line/test_damaged_record.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 9: the import inside a test is at the top.
- 12: `hot_segment` finds the open segment of a record.
- 21: the damage is the setup, in a fixture, and each test checks one behavior.

## done criteria

Neither file imports a deprecated path.

## notes

`topology.run(root, persistent=True)` is the form of pass 3 for `Runtime(root, persistent=True).run(topology)`, which goes in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
