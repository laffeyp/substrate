# Sprint 103 — Finish the `conformance` and `validate` commands

---
id: 103
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/conformance.py` and `src/substrate/cli/validate.py`: each opens with one plain sentence and imports its helpers from `cli/utils.py`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/conformance.py`
- `src/substrate/cli/validate.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstrings of the command functions do not change: click prints them as help.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/conformance.py`
- `src/substrate/cli/validate.py`

### Steps

**1.** `src/substrate/cli/conformance.py`, line 3, old:

```python
"""`substrate conformance` (F-CLI-4)."""
```

new:

```python
"""Defines `substrate conformance`, which runs the conformance checks and reports each one."""
```

**2.** `src/substrate/cli/conformance.py`, line 14, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

**3.** `src/substrate/cli/validate.py`, line 3, old:

```python
"""`substrate validate` (F-CLI-3)."""
```

new:

```python
"""Defines `substrate validate`, which checks a topology's declarations without running it."""
```

**4.** `src/substrate/cli/validate.py`, line 12, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

### Content assertions

- `grep -q '^from \.utils import ($' src/substrate/cli/conformance.py`
- `grep -q '^from \.utils import ($' src/substrate/cli/validate.py`
- `sh -c '! grep -n "_common" src/substrate/cli/conformance.py src/substrate/cli/validate.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/conformance.py src/substrate/cli/validate.py`
- `RUN ruff format --check src/substrate/cli/conformance.py src/substrate/cli/validate.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/conformance.py src/substrate/cli/validate.py`
- `RUN mypy src/substrate/cli/conformance.py src/substrate/cli/validate.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/conformance.py or cli/validate.py"`
- `RUN pytest tests/command_line/test_command_line.py`

## done criteria

Both command modules meet the form.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
