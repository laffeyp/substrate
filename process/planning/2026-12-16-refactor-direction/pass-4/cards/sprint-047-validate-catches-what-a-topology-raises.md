---
id: 047
status: pending
phase: 4
pass_kind: functional
---

# Sprint 047 — `substrate validate` catches what a Topology raises

## scope

`cli/validate.py` loads a `Topology` with `load_topology` and catches `RegistrationError`, the one error a refused Topology raises, in place of every exception. `tests/cli/test_validate.py` covers a Topology that cannot run and an attribute that is none.

## prerequisites

- 043 (gives `load_topology` and `console`), 044 (registers the command)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `docs/specs/product_spec/draft8.md`, F-CLI-3
- `src/substrate/cli/validate.py`
- `src/substrate/cli/utils.py`
- `src/substrate/topology/topology.py`

## signal contract

### Emits

- none — the command runs nothing

### Consumes

- the files under `context_files`

### Invariants

- A topology that can run gives the line of counts, `[OK] Topology validates.` and exit 0; one that cannot gives `[FAIL]` and exit 64.

## artifact contract

### Files created

- `tests/cli/test_validate.py`

### Files modified

- `src/substrate/cli/validate.py`

### Edits

**`src/substrate/cli/validate.py`**, lines 7–38. Old:

```python
import sys

import click

from substrate.topology.topology import Topology

from . import main
from .utils import (
    EXIT_CONFIG,
    _err,
    _load_attr,
)


@main.command()
@click.option(
    "--topology-module", "topology_module", required=True, help="path/to/module.py:attribute"
)
def validate(topology_module: str) -> None:
    """Static topology lint (F-CLI-3): undeclared event-kind references and parts no run can drive,
    a missing TerminationPolicy, wall-clock cooldown flags, and a counts summary. Runs nothing.
    Exit 0 (clean) / 64 (the topology is refused)."""
    try:
        topology: Topology = _load_attr(topology_module)
        topology.validate()
        topology.bodies_for_run()
    except click.ClickException as exc:
        _err.print(f"[FAIL] {exc.message}")
        sys.exit(EXIT_CONFIG)
    except Exception as exc:  # noqa: BLE001 — the CLI's top level: any failure becomes an [FAIL] line and an exit code
        _err.print(f"[FAIL] {type(exc).__name__}: {exc}")
        sys.exit(EXIT_CONFIG)
```

New:

```python
import sys
from typing import NoReturn

import click

from substrate.exceptions import RegistrationError
from substrate.utils import describe_error

from .utils import EXIT_CONFIG, console, load_topology


def _refuse(reason: str) -> NoReturn:
    console.print(f"[FAIL] {reason}")
    sys.exit(EXIT_CONFIG)


@click.command()
@click.option("--topology-module", required=True, help="path/to/module.py:attribute")
def validate(topology_module: str) -> None:
    """Check a topology's declarations, and run nothing.

    Reports a part that listens to an event nothing emits or that no run can drive, a missing
    TerminationPolicy, a wall-clock cooldown, and the count of each part.

    Exit: 0 the topology can run, 64 it is refused."""
    try:
        topology = load_topology(topology_module)
        topology.validate()
        topology.bodies_for_run()
    except click.ClickException as error:
        _refuse(error.message)
    except RegistrationError as error:
        _refuse(describe_error(error))
```

**`tests/cli/test_validate.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `substrate validate` refuses a topology no run can drive, and says why."""

import pytest
from click.testing import CliRunner

from substrate.cli import main
from substrate.cli.utils import EXIT_CONFIG
from substrate.topology.topology import Topology

without_initial = Topology()
no_topology = 3


@pytest.mark.parametrize(
    ("attribute", "reason"),
    [
        ("without_initial", "RegistrationError: topology has no initial producer"),
        ("no_topology", "is of type int, not a Topology"),
    ],
)
def test_what_no_run_can_drive_is_refused(attribute: str, reason: str) -> None:
    result = CliRunner().invoke(main, ["validate", "--topology-module", f"{__file__}:{attribute}"])

    assert result.exit_code == EXIT_CONFIG
    assert result.stderr.startswith("[FAIL] ")
    assert reason in result.stderr
```

### Content assertions

- `sh -c '! grep -nE "except Exception|noqa|from \. import main|_load_attr" src/substrate/cli/validate.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/validate.py tests/cli/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/validate.py tests/cli/test_validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,BLE001 src/substrate/cli/validate.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/test_structure.py` returns 0

## observation contract

### Expected log substrings

- For a Topology with no initial Producer: `[FAIL] RegistrationError: topology has no initial producer (nothing to do)`, exit 64.
- For an attribute that is the number 3: `[FAIL] <reference> is of type int, not a Topology`, exit 64.

## rules

- 12: uses `load_topology`, `console` and `describe_error`.
- 19: the error is caught by its class. What a module raises while it loads is already a `ClickException`, and an error in the library itself passes, with its traceback.

## done criteria

`substrate validate` reports every refusal it reported before and hides no other error.

## notes

Lines 40–49, which print the counts and the notes, stay as they are.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
