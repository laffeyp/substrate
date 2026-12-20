---
id: 126
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 126 — `run` is tested in its own file

## scope

`tests/substrate_command_line/test_run.py` holds every test of `substrate run`: the eight of `test_command_line.py`, which go from there, and the five of `test_failure_surfacing.py`, which go from there in card 133.

## prerequisites

- 113 (moves the files)
- 125 (changes `test_command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_run.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 125 leaves it
- `tests/substrate_command_line/test_failure_surfacing.py`, as card 113 leaves it
- `tests/fixtures/characterization/cli_failure.frames.json`
- `src/substrate_command_line/run.py` and `utils.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the thirteen tests is made in `test_run.py`.
- The pinned fixture does not change.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_run.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. These go, each with the two empty lines after it:

- line 14, `    EXIT_CONFIG,`
- lines 153–242, from `def test_run_topology_module_prints_root_and_exits_zero` to the end of `test_run_tail_verbose_includes_lifecycle`
- lines 447–454, the test `test_the_topology_name_option_is_gone`, the last of the file, with the two empty lines before it, because none follow it

**`test_run.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate run` prints and exits with: a run, a failed Producer and a refusal."""

import time
from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.record.locking import acquire_lock, release_lock
from substrate.record.record_reader import read_record
from substrate.topology.topology import Initial, Topology
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_FAILED, EXIT_LOCKED, EXIT_OK
from substrate_testing.assertions import normalize, pin_frames

_PINNED_FAILURE = (
    Path(__file__).resolve().parents[1] / "fixtures" / "characterization/cli_failure.frames.json"
)


class Note(Struct, frozen=True):
    text: str


class Ping(Struct, frozen=True):
    n: int


async def write(topic):
    yield Note(text=topic)


async def pinger(_input):
    raise RuntimeError("boom")
    yield Ping(n=1)


pinger.__qualname__ = "build.<locals>.<lambda>"

_WRITER = Producer(write, (Note,))
_PINGER = Producer(pinger, (Ping,))
essay = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
failing = Topology(producers=(_PINGER,), initial=(Initial(_PINGER, None),))

_MODULE_WITH_A_DATACLASS = """
from __future__ import annotations
from dataclasses import dataclass
from msgspec import Struct
from substrate import Initial, Producer, Topology


class Ping(Struct, frozen=True):
    n: int


@dataclass
class Configuration:
    repetitions: int = 3


async def pinger(configuration):
    yield Ping(n=configuration["repetitions"])


_pinger = Producer(pinger, (Ping,))
topology = Topology(
    producers=(_pinger,),
    initial=(Initial(_pinger, {"repetitions": Configuration().repetitions}),),
)
"""


def _run(reference: str, root: Path, *options: str) -> Result:
    arguments = ["--topology-module", reference, "--root", str(root)]
    return CliRunner().invoke(main, ["run", *arguments, *options])


def test_a_run_prints_the_root_of_its_record_and_no_warning(tmp_path: Path) -> None:
    result = _run(f"{__file__}:essay", tmp_path)

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == f"{tmp_path}\n"
    assert "WARNING" not in result.stderr


def test_a_tailed_run_prints_the_events_of_the_application(tmp_path: Path) -> None:
    result = _run(f"{__file__}:essay", tmp_path, "--tail")

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout == f"{tmp_path}\n"
    assert "text=tides" in result.stderr
    assert "substrate.RunFinalised" not in result.stderr


def test_a_verbose_tail_prints_the_lifecycle_too(tmp_path: Path) -> None:
    result = _run(f"{__file__}:essay", tmp_path, "--tail", "--verbose")

    assert result.exit_code == EXIT_OK, result.output
    assert "substrate.RunFinalised" in result.stderr


def test_a_module_may_hold_a_dataclass_with_postponed_annotations(tmp_path: Path) -> None:
    module = tmp_path / "configured.py"
    module.write_text(_MODULE_WITH_A_DATACLASS)

    result = _run(f"{module}:topology", tmp_path / "record")

    assert result.exit_code == EXIT_OK, result.stderr
    assert (tmp_path / "record").exists()


def test_a_failed_producer_is_counted_in_a_warning(tmp_path: Path) -> None:
    result = _run(f"{__file__}:failing", tmp_path)

    assert result.exit_code == EXIT_OK, result.output
    assert "WARNING: 1 ProducerFailed (read the record)" in result.stderr


def test_a_failed_producer_fails_a_strict_run(tmp_path: Path) -> None:
    assert _run(f"{__file__}:failing", tmp_path, "--strict").exit_code == EXIT_FAILED


def test_the_record_of_a_failed_producer_is_the_pinned_one(tmp_path: Path) -> None:
    _run(f"{__file__}:failing", tmp_path)

    assert pin_frames(normalize(list(read_record(tmp_path))), _PINNED_FAILURE) == []


def test_a_run_without_a_topology_is_refused(tmp_path: Path) -> None:
    result = CliRunner().invoke(main, ["run", "--root", str(tmp_path)])

    assert result.exit_code == EXIT_CONFIG


def test_the_option_that_named_a_topology_is_gone(tmp_path: Path) -> None:
    result = CliRunner().invoke(main, ["run", "--topology", "debate", "--root", str(tmp_path)])

    assert result.exit_code == 2
    assert "No such option" in result.output


def test_a_module_that_is_not_there_is_refused(tmp_path: Path) -> None:
    result = _run(f"{tmp_path / 'none.py'}:topology", tmp_path)

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{tmp_path}\n"


def test_a_module_that_fails_to_import_is_refused_with_its_error(tmp_path: Path) -> None:
    module = tmp_path / "broken.py"
    module.write_text("this_name_is_not_defined\n")

    result = _run(f"{module}:topology", tmp_path / "record")

    assert result.exit_code == EXIT_CONFIG
    assert f"failed to import {module}" in result.stderr
    assert "NameError" in result.stderr
    assert "Traceback" not in result.stderr


def test_an_attribute_that_is_no_topology_is_refused(tmp_path: Path) -> None:
    result = _run(f"{__file__}:write", tmp_path)

    assert result.exit_code == EXIT_CONFIG
    assert result.stdout == f"{tmp_path}\n"
    assert "is of type function, not a Topology" in result.stderr


def test_an_error_that_names_a_long_path_stays_on_one_line(tmp_path: Path) -> None:
    folder = tmp_path / ("long" * 20) / ("path" * 20)
    folder.mkdir(parents=True)
    module = folder / "module.py"
    module.write_text("present = 1\n")

    result = _run(f"{module}:absent", tmp_path / "record")

    assert result.exit_code == EXIT_CONFIG
    assert f"module {module} has no attribute 'absent'" in result.stderr


@pytest.mark.parametrize("following", [[], ["--tail"]])
def test_a_locked_record_is_refused(tmp_path: Path, following: list[str]) -> None:
    lock = acquire_lock(tmp_path, start_time=time.time())

    result = _run(f"{__file__}:essay", tmp_path, "--persistent", *following)
    release_lock(lock)

    assert result.exit_code == EXIT_LOCKED
    assert result.stdout == f"{tmp_path}\n"
    assert "[lock]" in result.stderr
```

### Content assertions

- `sh -c '! grep -nE "def test_run_|topology_name_option" tests/substrate_command_line/test_command_line.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_run.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_run.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_run.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_run.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check. Each runs a Topology through the command.

## rules

- 10: a file is named for the command it tests.
- 12: one helper gives the command its arguments.
- 21: what the command prints is compared whole where one line is all it prints.

## done criteria

A person who changes `run.py` finds its tests in one file.

## notes

Where the eight of `test_command_line.py` are: `test_run_topology_module_prints_root_and_exits_zero` is the first test; `…_missing_topology_is_config_error` is `test_a_run_without_a_topology_is_refused`; `…_prints_root_on_config_error_when_root_known` is `test_a_module_that_is_not_there_is_refused`; the import failure, the dataclass, the two tails and the option that is gone have one test each.

Where the five of `test_failure_surfacing.py` are: the warning, the strict exit, the run without a warning, the pinned frames and the long path have one test each. That file keeps its own until card 133 rewrites it, so for seven cards the five are run twice.

The pinned record names the Producer's body `build.<locals>.<lambda>`, so `pinger` is given that name. A Topology without a TerminationPolicy ends by quiescence, which the fixture names.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
