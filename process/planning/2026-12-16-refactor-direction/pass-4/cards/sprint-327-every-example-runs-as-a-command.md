---
id: 327
status: pending
phase: 4
pass_kind: functional
---

# Sprint 327 — every example runs as a command, and the command line reads its records

## scope

`tests/examples/test_examples_as_commands.py` is created. It starts each example with `python -m examples.<name>` in a process of its own, and reads each committed record with `substrate tail` and `substrate replay --level 2`. `tests/examples/test_examples_through_the_command_line.py`, which did this for the old examples, is removed.

## prerequisites

- 006 (what a run prints and returns)
- 120, 127, 134, 141, 167, 174, 181, 192, 200, 226, 232, 239, 246, 251, 258, 287, 292, 299 (the commands)
- 325 (compares fresh runs with the committed records)
- 326 (keeps the test of a name without an attribute)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_examples_through_the_command_line.py`
- `examples/command_line.py`, as card 006 creates it
- `examples/pipeline/command_line.py` and `examples/fanout_review/command_line.py`, as cards 232 and 251 create them
- `tests/conftest.py`, `repository_root`

## signal contract

### Emits

- no tag of the vocabulary; the test starts commands and reads records

### Consumes

- the files under `context_files`

### Invariants

- No run writes into the repository.

## artifact contract

### Files created

- `tests/examples/test_examples_as_commands.py`

### Files modified

- `tests/examples/test_examples_through_the_command_line.py`, removed

### Edits

**`tests/examples/test_examples_as_commands.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that every example runs with `python -m`, and that the command line reads its records."""

import subprocess
import sys
from pathlib import Path

import pytest
from click.testing import CliRunner

import examples
from substrate.cli import main
from substrate.cli.utils import EXIT_OK
from substrate.event.kinds import RUN_FINALISED, RUN_STARTED

EXAMPLES = Path(examples.__file__).parent
RUNNABLE = sorted(path.parent.name for path in EXAMPLES.glob("*/__main__.py"))
RECORDS = sorted(EXAMPLES.glob("*/records/*.record"))
FLAGS = {
    "code_evolution": ["--generations", "1", "--candidates", "1"],
    "fanout_review": ["--ref", "HEAD"],
}
PAUSED = 2


def _name(record):
    return f"{record.parent.parent.name}-{record.stem}"


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", RUNNABLE)
def test_an_example_runs_with_python_m(name, tmp_path, repository_root):
    root = tmp_path / name
    command = [sys.executable, "-m", f"examples.{name}", "--root", str(root), *FLAGS.get(name, [])]

    finished = subprocess.run(
        command, cwd=repository_root, capture_output=True, text=True, check=False
    )

    assert finished.returncode == (PAUSED if name == "pipeline" else 0), finished.stderr
    assert finished.stdout == f"{root}\n"


@pytest.mark.parametrize("record", RECORDS, ids=_name)
def test_tail_shows_a_committed_record_from_its_start_to_its_end(record):
    result = CliRunner().invoke(main, ["tail", str(record)])

    assert result.exit_code == EXIT_OK, result.output
    assert RUN_STARTED in result.output
    assert RUN_FINALISED in result.output


@pytest.mark.parametrize("record", RECORDS, ids=_name)
def test_replay_verifies_the_decisions_of_a_committed_record(record):
    result = CliRunner().invoke(main, ["replay", str(record), "--level", "2"])

    assert result.exit_code == EXIT_OK, result.output
    assert "[OK] Level 2 replay successful." in result.output
```

**`tests/examples/test_examples_through_the_command_line.py`**: `git rm` the file.

| Old test | Checked now in |
| --- | --- |
| `test_run_example_via_cli` | `test_an_example_runs_with_python_m` |
| `test_unknown_example_errors_cleanly` | `tests/cli/test_failure_surfacing.py`, line 151 |
| `test_a_name_without_a_module_path_errors_cleanly` | `tests/cli/test_utils.py`, card 326 |
| `test_tail_a_committed_record` | `test_tail_shows_a_committed_record_from_its_start_to_its_end` |
| `test_the_pair_coding_record_is_named_pair_coding` | `test_committed_records.py`, card 325 |
| `test_committed_record_is_current` | `test_committed_records.py`, card 325 |

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 pytest tests/examples/test_examples_as_commands.py --collect-only -q | grep -q "^60 tests collected"'`
- `sh -c '! test -e tests/examples/test_examples_through_the_command_line.py'`

### Command exit codes

- `git rm tests/examples/test_examples_through_the_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_examples_as_commands.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_examples_as_commands.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_examples_as_commands.py` returns 0

## observation contract

### Driving steps

- `python -m examples.<name> --root <folder>` for the 18 examples, on their stand-ins; `code_evolution` with one program of one generation, `fanout_review` against `HEAD`.

### Expected output

- The folder of the record on standard output, and exit code 0; 2 for `pipeline`, which pauses for its operator.

## rules

- 12: uses `CliRunner`, the kinds in `event/kinds.py` and the fixture `repository_root`.
- 21: the test types what a person types.

## done criteria

The first line of the pass's gate, that every example runs with `python -m`, is a test.

## notes

C12: the old file names `ci_configurations.py`, which card 347 removes.

The examples' own `test_command_line.py` call `main()` with the flags. This test is the one that starts `__main__.py`.

There are 18 examples and 21 records: two each for `natural_conversation`, `game_of_life` and `code_synthesis`, one for each other. So 18, 21 and 21 tests.

`fanout_review` compares with `HEAD`, which every checkout has; its default, `HEAD~1`, is not in a checkout of depth one, such as the one CI makes. `code_evolution` would otherwise run its gate up to 16 times.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
