---
id: 125
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 125 — `validate` is tested in its own file

## scope

The five tests of `substrate validate` in `tests/substrate_command_line/test_command_line.py` move to `test_validate.py`, which declares its topologies as Python and not as a text it writes to a file. The one topology that cannot be built stays a text.

## prerequisites

- 113 (moves both files)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `tests/substrate_command_line/test_validate.py`, as card 113 leaves it
- `tests/substrate_command_line/test_command_line.py`, as card 113 leaves it
- `src/substrate_command_line/validate.py`

## signal contract

### Emits

- none; tests only

### Consumes

- the files under `context_files`

### Invariants

- Every assertion of the five tests is made in `test_validate.py`.

## artifact contract

### Files created

- none

### Files modified

- `tests/substrate_command_line/test_validate.py`
- `tests/substrate_command_line/test_command_line.py`

### Edits

**`test_command_line.py`**. Line numbers are those of `tests/cli/test_command_line.py` at `de6c351f`. These go, each with the two empty lines after it:

- lines 294–312, the test `test_validate_module`
- lines 346–404, from `_VALIDATE_MODULE = """` to the end of the test `test_cli_validate_notes_a_missing_termination_policy`

**`test_validate.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what `substrate validate` counts in a topology that can run, and why it refuses one."""

from pathlib import Path

import pytest
from click.testing import CliRunner, Result
from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.termination.policy import quiescence
from substrate.topology.topology import Initial, Topology
from substrate.trigger import Once, Trigger
from substrate_command_line import main
from substrate_command_line.utils import EXIT_CONFIG, EXIT_OK


class Note(Struct, frozen=True):
    text: str


class Letter(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


_WRITER = Producer(write, (Note,))


def _rewriting_on(event_type: type[Struct], external: tuple[type[Struct], ...] = ()) -> Topology:
    rewrite = Trigger(
        on=event_type, start=_WRITER, input=lambda context: context.event.text, policy=Once()
    )
    return Topology(
        producers=(_WRITER,),
        initial=(Initial(_WRITER, "tides"),),
        triggers=(rewrite,),
        termination=quiescence(),
        external=external,
    )


complete = _rewriting_on(Note)
with_an_external_event = _rewriting_on(Letter, external=(Letter,))
without_policy = Topology(producers=(_WRITER,), initial=(Initial(_WRITER, "tides"),))
without_initial = Topology()
no_topology = 3

_UNDECLARED_EVENT = """
from msgspec import Struct
from substrate import Initial, Producer, Topology, Trigger


class Note(Struct, frozen=True):
    text: str


class Letter(Struct, frozen=True):
    text: str


async def write(topic):
    yield Note(text=topic)


writer = Producer(write, (Note,))
topology = Topology(
    producers=(writer,),
    initial=(Initial(writer, "tides"),),
    triggers=(Trigger(on=Letter, start=writer, input=lambda context: "rivers"),),
)
"""


def _validate(reference: str) -> Result:
    return CliRunner().invoke(main, ["validate", "--topology-module", reference])


@pytest.mark.parametrize("attribute", ["complete", "with_an_external_event"])
def test_the_parts_of_a_topology_that_can_run_are_counted(attribute: str) -> None:
    result = _validate(f"{__file__}:{attribute}")

    assert result.exit_code == EXIT_OK, result.output
    assert result.stdout.splitlines() == [
        "1 Producer kinds, 1 Triggers, 0 Routes, 0 Views, 1 TerminationPolicy.",
        "[OK] Topology validates.",
    ]


def test_a_missing_termination_policy_is_noted() -> None:
    result = _validate(f"{__file__}:without_policy")

    assert result.exit_code == EXIT_OK, result.output
    assert "0 TerminationPolicy." in result.stdout
    assert "the run defaults to quiescence" in result.stdout


@pytest.mark.parametrize(
    ("attribute", "reason"),
    [
        ("without_initial", "RegistrationError: topology has no initial producer"),
        ("no_topology", "is of type int, not a Topology"),
    ],
)
def test_what_no_run_can_drive_is_refused(attribute: str, reason: str) -> None:
    result = _validate(f"{__file__}:{attribute}")

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert reason in result.stderr


def test_a_trigger_on_an_event_nothing_emits_is_refused(tmp_path: Path) -> None:
    module = tmp_path / "undeclared.py"
    module.write_text(_UNDECLARED_EVENT)

    result = _validate(f"{module}:topology")

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert "no producer emits Letter" in result.stderr
```

### Content assertions

- `sh -c '! grep -n "validate\"" tests/substrate_command_line/test_command_line.py | grep -v "^[0-9]*:        \"validate\",$"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/substrate_command_line/test_validate.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,E722,BLE001,S110,B904,PT011 tests/substrate_command_line/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/substrate_command_line/test_validate.py tests/substrate_command_line/test_command_line.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/substrate_command_line/test_validate.py tests/substrate_command_line/test_command_line.py` returns 0

## observation contract

None; the tests are the check.

## rules

- 10: a file is named for the command it tests.
- 12: the old file had one clean topology twice, once for each way to write it.
- 21: each test names what the command does.

## done criteria

`test_command_line.py` names `validate` only in the list of the verbs.

## notes

Where the five are: `test_validate_module` and `test_cli_validate_clean_topology_reports_counts` are the case `complete`; `…_admits_trigger_on_external_kind` is the case `with_an_external_event`; `…_flags_undeclared_kind` is the last test; `…_notes_a_missing_termination_policy` keeps its three assertions.

A Trigger on an event that nothing emits is refused when its Topology is built, so it would break the import of the test itself. The command loads it from a file.

`external` is a deprecated form, and its case goes with it in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
