---
id: 041
status: pending
phase: 4
pass_kind: functional
---

# Sprint 041 — a command loads a Topology, and loads its module once

## scope

`cli/utils.py` gains `load_attribute`, which loads the module a reference names once and returns the attribute as an `object`, and `load_topology`, which returns a `Topology` or refuses. `_load_attr` stays as a call of the first until card 054. `tests/cli/test_utils.py` covers both.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/utils.py`
- `src/substrate/utils.py`
- `src/substrate/topology/topology.py`

## signal contract

### Emits

- none — loading a module runs no topology

### Consumes

- the files under `context_files`

### Invariants

- Every refusal is a `click.ClickException`, as today.
- A module that fails to import leaves no entry in `sys.modules`.

## artifact contract

### Files created

- `tests/cli/test_utils.py`

### Files modified

- `src/substrate/cli/utils.py`

### Edits

**`src/substrate/cli/utils.py`**, lines 10–12. Old:

```python
import uuid
from pathlib import Path
from typing import Any
```

New:

```python
import uuid
from functools import cache
from pathlib import Path
from types import ModuleType
from typing import Any
```

**`src/substrate/cli/utils.py`**, line 24. Old:

```python
from substrate.record.live import attach
```

New:

```python
from substrate.record.live import attach
from substrate.topology.topology import Topology
from substrate.utils import describe_error
```

**`src/substrate/cli/utils.py`**, lines 36–55, the whole of `_load_attr`. Old:

```python
def _load_attr(spec: str) -> Any:
    if ":" not in spec:
        raise click.ClickException(f"expected path/to/module.py:attribute, got {spec!r}")
    path_str, attr_name = spec.split(":", 1)
    path = Path(path_str)
    if not path.exists():
        raise click.ClickException(f"module not found: {path}")
    mod_spec = importlib.util.spec_from_file_location(f"_substrate_mod_{uuid.uuid4().hex}", path)
    if mod_spec is None or mod_spec.loader is None:
        raise click.ClickException(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(mod_spec)
    sys.modules[mod_spec.name] = module
    try:
        mod_spec.loader.exec_module(module)
    except Exception as exc:
        sys.modules.pop(mod_spec.name, None)
        raise click.ClickException(f"failed to import {path}: {type(exc).__name__}: {exc}") from exc
    if not hasattr(module, attr_name):
        raise click.ClickException(f"module {path} has no attribute {attr_name!r}")
    return getattr(module, attr_name)
```

New:

```python
@cache
def _load_module(path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(f"_substrate_mod_{uuid.uuid4().hex}", path)
    if spec is None or spec.loader is None:
        raise click.ClickException(f"cannot load module: {path}")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    try:
        spec.loader.exec_module(module)
    except Exception as error:
        del sys.modules[spec.name]
        raise click.ClickException(f"failed to import {path}: {describe_error(error)}") from error
    return module


def load_attribute(reference: str) -> object:
    path_text, separator, name = reference.partition(":")
    if not separator:
        raise click.ClickException(f"expected path/to/module.py:attribute, got {reference!r}")
    path = Path(path_text)
    if not path.exists():
        raise click.ClickException(f"module not found: {path}")
    module = _load_module(path.resolve())
    if not hasattr(module, name):
        raise click.ClickException(f"module {path} has no attribute {name!r}")
    return getattr(module, name)


def load_topology(reference: str | None) -> Topology:
    if reference is None:
        raise click.ClickException("--topology-module is required")
    topology = load_attribute(reference)
    if not isinstance(topology, Topology):
        raise click.ClickException(
            f"{reference} is of type {type(topology).__name__}, not a Topology"
        )
    return topology


def _load_attr(spec: str) -> Any:
    return load_attribute(spec)
```

**`tests/cli/test_utils.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests what the commands share: loading a topology, showing an event and following a run."""

from pathlib import Path

import click
import pytest

from substrate.cli.utils import load_attribute, load_topology


def test_a_module_named_twice_is_loaded_once(tmp_path: Path) -> None:
    module = tmp_path / "module.py"
    module.write_text("class Approved:\n    pass\n")

    first = load_attribute(f"{module}:Approved")
    second = load_attribute(f"{module}:Approved")

    assert first is second


def test_an_attribute_that_is_no_topology_is_refused(tmp_path: Path) -> None:
    module = tmp_path / "module.py"
    module.write_text("topology = 3\n")

    with pytest.raises(click.ClickException, match="is of type int, not a Topology"):
        load_topology(f"{module}:topology")


def test_a_topology_that_is_not_named_is_refused() -> None:
    with pytest.raises(click.ClickException, match="--topology-module is required"):
        load_topology(None)
```

### Content assertions

- `grep -n "^def load_attribute(reference: str) -> object:" src/substrate/cli/utils.py`
- `grep -n "^def load_topology(reference: str | None) -> Topology:" src/substrate/cli/utils.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/cli/utils.py tests/cli/test_utils.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/cli tests/examples/test_examples_through_the_command_line.py` returns 0

## observation contract

### Expected log substrings

- For an attribute that is the number 3: `<path>:topology is of type int, not a Topology`.
- For a module that raises `NameError`: `failed to import <path>: NameError: ...`, as today.

## rules

- 11: where a module comes from and how often it is loaded is known in `_load_module` alone.
- 12: uses `functools.cache`, and `describe_error` of `substrate.utils` for the text of an error.
- 14: loading a module, finding an attribute and checking its type are three functions.
- 16: what the user names is checked once, where it enters, and is a `Topology` from there on.
- 21: the tests give a file and read what comes back.

## done criteria

A command can ask for a `Topology` and gets one, or a refusal that says why.

## notes

**Why the module is loaded once.** `substrate resume` takes two references, often into one file. Loaded twice, the file gives two classes of one name. A probe showed what follows in the new form: an `Initial` whose input is of the second class starts an input Producer that emits the first, and the run records `substrate.ProducerEmittedInvalidEvent` and stays paused. With one load it finalises.

**Why the name is not the module's path.** The module stays in `sys.modules` under a name of its own, so that annotations kept as text are still resolved while the topology runs. `test_run_topology_module_with_future_annotations_and_dataclass` covers it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
