---
id: 009
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 009 — the public name comes from `utils.py`, and is tested

## scope

`substrate` takes `substrate_home` from `utils.py`, and `tests/test_utils.py` tests where it points.

## prerequisites

- 007 (changes `src/substrate/__init__.py`)
- 008

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/__init__.py`, as card 007 leaves it
- `src/substrate/utils.py`, as card 008 leaves it

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` does not change.

## artifact contract

### Files created

- `tests/test_utils.py`

### Files modified

- `src/substrate/__init__.py`

### Edits

Each old text stands once in the file.

**`src/substrate/__init__.py`**, lines 14–16 at `de6c351f`. Old:

```python
from .producer.topology_producer import Export, topology_producer
from .installation.home import substrate_home
from .topology.join import Join
```

New:

```python
from .producer.topology_producer import Export, topology_producer
from .topology.join import Join
```

**`src/substrate/__init__.py`**, line 45 at `de6c351f`. Old:

```python
from .utils import describe_error
```

New:

```python
from .utils import describe_error, substrate_home
```

**`tests/test_utils.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the directory substrate keeps its state in."""

from pathlib import Path

import pytest

from substrate import substrate_home


def test_the_home_is_the_one_the_environment_names(monkeypatch, tmp_path):
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))

    assert substrate_home() == tmp_path


@pytest.mark.parametrize("configured", [None, ""])
def test_without_a_name_in_the_environment_it_is_in_the_home_of_the_user(monkeypatch, configured):
    if configured is None:
        monkeypatch.delenv("SUBSTRATE_HOME", raising=False)
    else:
        monkeypatch.setenv("SUBSTRATE_HOME", configured)

    assert substrate_home() == Path.home() / ".substrate"
```

### Content assertions

- `sh -c '! grep -n "installation" src/substrate/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/__init__.py tests/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/__init__.py tests/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_utils.py tests/test_public_api.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: the test of a module at the top of the library stands at the top of `tests/`, as `tests/test_encoding.py` does.
- 21: each test sets the environment and asks for the directory.

## done criteria

No line of `substrate/__init__.py` names `installation`.

## notes

No test asked for this function's answer before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
