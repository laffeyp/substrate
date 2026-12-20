---
id: 132
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 132 — `stats` is tested in its own file, and the group's help is what is left

## scope

The test of `substrate stats` moves from `tests/substrate_command_line/test_command_line.py` to a new `test_stats.py`. What is left in `test_command_line.py` is the tests of the command group itself: its verbs and its help.

## prerequisites

- 131 (the last card that takes a test of one command out of the file)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_command_line.py`, as card 131 leaves it
- `src/substrate_command_line/stats.py`
- `src/substrate_command_line/__init__.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the five tests the file still holds, one of `stats` and four of the group, is made in one of the two files.

## artifact contract

### Files created

- `tests/substrate_command_line/test_stats.py`

### Files modified

- `tests/substrate_command_line/test_command_line.py`

### Edits

**`tests/substrate_command_line/test_stats.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate stats` prints a run's sidecar, and says when there is none."""

from pathlib import Path

from click.testing import CliRunner
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
from substrate_command_line import main
from substrate_command_line.utils import EXIT_OK


class Note(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))
_ESSAY = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))


async def test_the_entries_of_a_sidecar_are_counted_and_printed(tmp_path: Path) -> None:
    await _ESSAY.run(tmp_path, writer_stats=True)

    result = CliRunner().invoke(main, ["stats", str(tmp_path), "--sidecar", "writer_stats"])

    heading, *entries = result.stdout.splitlines()
    assert result.exit_code == EXIT_OK, result.output
    assert heading == f"writer_stats: {len(entries)} record(s)"
    assert entries


async def test_a_run_that_kept_no_sidecar_is_said_to_have_none(tmp_path: Path) -> None:
    await _ESSAY.run(tmp_path)

    result = CliRunner().invoke(main, ["stats", str(tmp_path)])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == ""
    assert result.stderr.startswith("[empty] no writer_stats sidecar at ")
```

**`test_command_line.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the verbs of the command `substrate` and the help it prints."""

import pytest
from click.testing import CliRunner

from substrate_command_line import main
from substrate_command_line.utils import EXIT_OK

VERBS = [
    "conformance",
    "inspect",
    "install",
    "narrate",
    "replay",
    "resume",
    "run",
    "stats",
    "tail",
    "validate",
]
VERBS_OF_THE_APP = ("builder", "bundle", "chat", "daemon", "handoff", "language", "session")


def test_the_command_has_its_ten_verbs() -> None:
    assert sorted(main.commands) == VERBS


def test_the_help_lists_the_ten_verbs() -> None:
    result = CliRunner().invoke(main, ["--help"])

    listed = [line.split()[0] for line in result.output.split("Commands:")[1].split("\n") if line]
    assert result.exit_code == EXIT_OK, result.output
    assert listed == VERBS


def test_the_command_without_a_verb_prints_its_help() -> None:
    result = CliRunner().invoke(main, [])

    assert result.exit_code == EXIT_OK, result.output
    assert result.output == CliRunner().invoke(main, ["--help"]).output


@pytest.mark.parametrize("verb", VERBS_OF_THE_APP)
def test_a_verb_of_the_app_is_not_a_verb_of_the_library(verb: str) -> None:
    result = CliRunner().invoke(main, [verb])

    assert result.exit_code != EXIT_OK
    assert "No such command" in result.output
```

### Content assertions

- `sh -c 'test "$(wc -l < tests/substrate_command_line/test_command_line.py)" -lt 70'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_stats.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_stats.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_stats.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: each file is named for the command it tests, and the one left for the group.
- 21: each test is named for a behavior.

## done criteria

`test_command_line.py` runs no Topology.

## notes

The list of verbs the help prints is compared whole, so it holds none of the app's. The old test asked for two names in it and for none of seven. The old `test_a_program_verb_is_not_a_command` tried `chat` alone.

The empty sidecar had no test.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
