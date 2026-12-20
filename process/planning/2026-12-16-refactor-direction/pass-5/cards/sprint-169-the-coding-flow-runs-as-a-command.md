---
id: 169
status: pending
phase: 5
pass_kind: functional
---

# Sprint 169 — the coding flow runs as a command

## scope

`python -m example_topologies.coding_flow` runs the coding flow with its own flags: `--model`, `--candidates`, `--rounds` and `--timeout`, beside the `--root` every example topology takes.

## prerequisites

- 168 (the models of the command, and the record every runnable example has)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The examples"
- `example_topologies/command_line.py`
- `example_topologies/code_evolution/command_line.py`, the pattern
- `example_topologies/coding_flow/ci_configuration.py`
- `tests/example_topologies/test_examples_as_commands.py`

## signal contract

### Emits

- the events of `CodingFlow`; the card declares none

### Consumes

- the files under `context_files`

### Invariants

- Without `--model` the command calls no model.
- The exit codes are those of `run_example`: 0, 1 and 2, and 2 for an argument that is refused.

## artifact contract

### Files created

- `example_topologies/coding_flow/__main__.py`
- `example_topologies/coding_flow/command_line.py`
- `tests/example_topologies/coding_flow/test_command_line.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two lines of a tree (checklist F4)
- `example_topologies/README.md`, one row and one paragraph

### Edits

**`__main__.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the coding flow as a command; its `--help` lists the flags."""

import sys

from .command_line import main

sys.exit(main())
```

**`command_line.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The flags of the coding flow, and its run from the command line."""

from __future__ import annotations

from argparse import ArgumentParser
from collections.abc import Sequence

from example_topologies.command_line import run_example, run_flags

from .ci_configuration import TASK, ci_responders, walkthrough_responders
from .topology import CodingFlow


def main(argv: Sequence[str] | None = None) -> int:
    parser = _parser()
    arguments = parser.parse_args(argv)
    if arguments.candidates < 1:
        parser.error(f"--candidates must be >= 1, got {arguments.candidates}")
    models = arguments.model
    flow = CodingFlow(
        TASK,
        responders=(
            ci_responders(TASK, arguments.candidates)
            if models is None
            else walkthrough_responders(models)
        ),
        n=arguments.candidates,
        max_rounds=arguments.rounds,
        timeout=arguments.timeout,
        deterministic=models is None,
    )
    return run_example(flow.run(arguments.root))


def _parser() -> ArgumentParser:
    parser = ArgumentParser(
        prog="python -m example_topologies.coding_flow",
        description=(
            "Models write a small program in two files. A gate runs ruff, mypy and pytest on each "
            "candidate, and a round that fails is corrected by the next."
        ),
        parents=[run_flags()],
    )
    parser.add_argument(
        "--model",
        nargs="+",
        help="the Ollama models that write, each a candidate in turn; stand-ins if left out",
    )
    parser.add_argument(
        "--candidates", type=int, default=3, help="how many candidates a round has; %(default)s"
    )
    parser.add_argument(
        "--rounds", type=int, default=2, help="how many rounds there are at most; %(default)s"
    )
    parser.add_argument(
        "--timeout", type=float, default=60.0, help="the most seconds the gate may take"
    )
    return parser
```

**`test_command_line.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the coding flow makes the candidates and the rounds it is asked for."""

import pytest

from example_topologies.best_of_n import Candidate, Exhausted, Solved, Verdict
from example_topologies.coding_flow.command_line import main
from tests.support.recorded_events import recorded


def test_the_last_of_the_candidates_passes_the_gate(tmp_path):
    exit_code = main(["--candidates", "2", "--root", str(tmp_path)])

    assert exit_code == 0
    assert len(recorded(tmp_path, Candidate)) == 2
    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=1)]


def test_a_gate_without_time_fails_every_round(tmp_path):
    main(["--candidates", "1", "--rounds", "2", "--timeout", "0.01", "--root", str(tmp_path)])

    assert {verdict.summary for verdict in recorded(tmp_path, Verdict)} == {
        "gate timed out after 0.01s"
    }
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=2)]


def test_no_candidates_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit) as refusal:
        main(["--candidates", "0", "--root", str(tmp_path)])

    assert refusal.value.code == 2
    assert "--candidates must be >= 1, got 0" in capsys.readouterr().err
```

**`FORM-substrate.md`**, in the tree of "The examples", under `coding_flow/`. Old:

```
    __init__.py
    ci_configuration.py
    gate.py
```

New:

```
    __init__.py
    __main__.py
    ci_configuration.py
    command_line.py
    gate.py
```

**`example_topologies/README.md`**, the table. Old:

```
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task`, `--inner-root` |
```

New:

```
| `code_synthesis` | code is checked while it is written, in a run inside another run | `--task`, `--inner-root` |
| `coding_flow` | several models write a program, a gate tests each, and a round that fails is corrected | `--candidates`, `--rounds`, `--timeout` |
```

In the same file. Old:

```
The gate of `code_evolution` runs ruff, mypy and pytest on each program. They are in the extra `dev`,
so this example needs `uv sync --extra dev`. Without them every program fails the gate.
```

New:

```
The gate of `code_evolution` and `coding_flow` runs ruff, mypy and pytest on each program. They are in
the extra `dev`, so these two need `uv sync --extra dev`. Without them every program fails the gate.
```

Old:

```
stderr what is in the record. `--model` of `code_evolution` takes several names, and its candidates
take turns between them.
```

New:

```
stderr what is in the record. `--model` of `code_evolution` and of `coding_flow` takes several names,
and their candidates take turns between them.
```

### Content assertions

- `sh -c 'uv run --locked --extra dev --python 3.12 python -m example_topologies.coding_flow --help | grep -q -- "--candidates"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check example_topologies/coding_flow tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check example_topologies/coding_flow tests/example_topologies/coding_flow` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/coding_flow/test_command_line.py tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/example_topologies/test_committed_records.py tests/example_topologies/test_examples_as_commands.py -k coding_flow` returns 0

## observation contract

`test_examples_as_commands.py` finds the new folder by its `__main__.py`, runs the command in a process of its own, and reads its record with `substrate tail` and `substrate replay`.

## rules

- 12: the flags every example takes and the run itself come from `example_topologies/command_line.py`.
- 18: the arguments are read at the edge, and the class is handed what it needs.

## done criteria

The flow runs as every example topology does.

## notes

The flags bear the names they have in `best_of_n_verified/` (`--candidates`, `--rounds`) and in `code_evolution/` (`--model` with several names, `--timeout`). The class takes any `n`, as the function did; the command refuses fewer than one, as the other two do.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One command and its test, one concept.
