---
id: 133
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 133 — `narrate` is tested in its own file

## scope

`tests/substrate_command_line/test_failure_surfacing.py` becomes `test_narrate.py` and holds the three tests of `substrate narrate`. Its other six tests are in `test_run.py` and `test_inspect.py` since cards 126 and 129.

## prerequisites

- 118 (names the file in its commands)
- 126 (the five tests of `run`)
- 129 (the test of `inspect`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_failure_surfacing.py`, as card 113 leaves it
- `src/substrate_command_line/narrate.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the nine tests is made, in one of the three files.

## artifact contract

### Files created

- `tests/substrate_command_line/test_narrate.py`, by `git mv`

### Files modified

- none

### Edits

1. The move:

```
git mv tests/substrate_command_line/test_failure_surfacing.py tests/substrate_command_line/test_narrate.py
```

2. **`test_narrate.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate narrate` tells a run's failures, and cries no wolf over a good run."""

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


async def give_up(_topic):
    raise RuntimeError("boom")
    yield Note(text="never")


def _essay(body) -> Topology:
    writer = Producer(body, (Note,))
    return Topology(producers=(writer,), initial=(Initial(writer, "tides"),))


async def test_a_summary_counts_the_failures_in_its_first_line(tmp_path: Path) -> None:
    await _essay(give_up).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path), "--summary"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith("Run finalised WITH 1 FAILURE: ")


async def test_a_summary_of_a_good_run_names_no_failure(tmp_path: Path) -> None:
    await _essay(write).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path), "--summary"])

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.startswith("Run finalised")
    assert "FAILURE" not in result.stdout


async def test_a_story_tells_a_failure_and_counts_it_at_its_end(tmp_path: Path) -> None:
    await _essay(give_up).run(tmp_path)

    result = CliRunner().invoke(main, ["narrate", str(tmp_path)])

    assert result.exit_code == EXIT_OK, result.output
    assert "FAILED" in result.stdout
    assert result.stderr.startswith("[warning] 1 authoring failure(s) above")
```

### Content assertions

- `test ! -e tests/substrate_command_line/test_failure_surfacing.py`
- `sh -c 'test "$(grep -cE "def test_(a_failed_producer_is_counted_in_a_warning|a_failed_producer_fails_a_strict_run|a_run_prints_the_root_of_its_record_and_no_warning|the_record_of_a_failed_producer_is_the_pinned_one|an_error_that_names_a_long_path_stays_on_one_line)\(" tests/substrate_command_line/test_run.py)" -eq 5'`
- `grep -q "def test_a_producer_the_record_does_not_hold_is_refused_in_one_line" tests/substrate_command_line/test_inspect.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_narrate.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_narrate.py tests/substrate_command_line/test_run.py tests/substrate_command_line/test_inspect.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a file is named for the command it tests.
- 21: a record is made by a run of the library, and the command under test is the one called through `CliRunner`.

## done criteria

Every command of `substrate` but `conformance`'s suite has its tests in one file of its name.

## notes

No test goes. The five of `run` are `test_a_failed_producer_is_counted_in_a_warning`, `test_a_failed_producer_fails_a_strict_run`, `test_a_run_prints_the_root_of_its_record_and_no_warning`, `test_the_record_of_a_failed_producer_is_the_pinned_one` and `test_an_error_that_names_a_long_path_stays_on_one_line`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
