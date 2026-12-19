---
id: 186
status: pending
phase: 4
pass_kind: observation
---

# Sprint 186 — the cost of a program is tested

## scope

`tests/examples/code_evolution/test_cost.py` is created. It checks that a smaller program costs less and that what cannot be measured has no cost.

## prerequisites

- 185 (creates `cost.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/code_evolution/cost.py`, as card 185 creates it
- `tests/examples/test_code_evolution.py`, lines 72–82

## signal contract

### Emits

- none; no Topology runs

### Consumes

- the files under `context_files`

### Invariants

- The old test stays until card 193.

## artifact contract

### Files created

- `tests/examples/code_evolution/test_cost.py`

### Files modified

- none

### Edits

**`tests/examples/code_evolution/test_cost.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a smaller program costs less and that one that cannot be read has no cost."""

import pytest

from examples.code_evolution.cost import syntax_cost

_TERSE = "def f(x: int) -> int:\n    return x + 1\n"
_VERBOSE = "def f(x: int) -> int:\n    y = x\n    z = 1\n    return y + z\n"


def test_a_smaller_program_costs_less():
    assert 0 < syntax_cost({"m.py": _TERSE}) < syntax_cost({"m.py": _VERBOSE})


def test_the_cost_of_a_program_is_that_of_its_python_files_together():
    both = syntax_cost({"a.py": _TERSE, "b.py": _VERBOSE, "README.md": "# Two modules"})

    assert both == syntax_cost({"a.py": _TERSE}) + syntax_cost({"b.py": _VERBOSE})


@pytest.mark.parametrize("files", [{}, {"README.md": "# None"}, {"m.py": "def f(:"}])
def test_what_is_not_readable_python_has_no_cost(files):
    assert syntax_cost(files) is None
```

### Content assertions

- `sh -c 'test "$(grep -c "^def test_" tests/examples/code_evolution/test_cost.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/code_evolution/test_cost.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/code_evolution/test_cost.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/code_evolution/test_cost.py` returns 0

## observation contract

### Input fixtures

- Two functions that do the same, one longer; no file; a file that is not Python; a file that does not parse.

### Expected output

- The order of the two costs, their sum, and `None` three times.

## rules

- 21: the function is called as the evaluator calls it, with the files of a program.

## done criteria

The three tests, five cases in all, pass.

## notes

C12: the two checks of `test_ast_cost_rewards_smaller_programs` are in the first and third tests.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
