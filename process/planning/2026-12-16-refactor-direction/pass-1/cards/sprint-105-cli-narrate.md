# Sprint 105 — Finish the `narrate` command

---
id: 105
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/narrate.py`: it opens with one plain sentence and imports its helpers from `cli/utils.py`, reading `FAILURE_KINDS` by its own name. `cli/_common.py` drops the old name `_FAILURE_KINDS`, which nothing reads after this card. Verifiable property: `narrate.py` passes the structure test and the form lint, and `_FAILURE_KINDS` is gone from `src/substrate`.

## prerequisites

- 101 (creates `cli/utils.py` with `FAILURE_KINDS`)
- 102 (leaves `cli/_common.py` as quoted here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/narrate.py`
- `src/substrate/cli/_common.py`

## signal contract

### Emits

none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The docstring of the command function does not change: click prints it as help.

## artifact contract

### Files created

none

### Files modified

- `src/substrate/cli/narrate.py`
- `src/substrate/cli/_common.py`

### Steps

**1.** `src/substrate/cli/narrate.py`, line 3, old:

```python
"""`substrate narrate`."""
```

new:

```python
"""Defines `substrate narrate`, which tells a run record as prose or prints its summary."""
```

**2.** `src/substrate/cli/narrate.py`, lines 13–16, old:

```python
from ._common import (
    _FAILURE_KINDS,
    _err,
)
```

new:

```python
from .utils import (
    FAILURE_KINDS,
    _err,
)
```

**3.** `src/substrate/cli/narrate.py`, line 74, old:

```python
        if line.kind in _FAILURE_KINDS:
```

new:

```python
        if line.kind in FAILURE_KINDS:
```

**4.** `src/substrate/cli/_common.py`, lines 24–28 as card 102 leaves it, old:

```python
    _producer_label,
)
from .utils import FAILURE_KINDS as _FAILURE_KINDS

__all__ = [
```

new:

```python
    _producer_label,
)

__all__ = [
```

**5.** `src/substrate/cli/_common.py`, lines 34–36 as card 102 leaves it, old:

```python
    "EXIT_SIGINT",
    "_FAILURE_KINDS",
    "_err",
```

new:

```python
    "EXIT_SIGINT",
    "_err",
```

### Content assertions

- `sh -c '! grep -rnw "_FAILURE_KINDS" src/substrate --include=*.py'`
- `sh -c '! grep -n "_common" src/substrate/cli/narrate.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/narrate.py src/substrate/cli/_common.py`
- `RUN ruff format --check src/substrate/cli/narrate.py src/substrate/cli/_common.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/narrate.py src/substrate/cli/_common.py`
- `RUN mypy src/substrate/cli/narrate.py src/substrate/cli/_common.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/narrate.py"`
- `RUN pytest tests/command_line`

## done criteria

The command module meets the form, and the set of failure kinds has one name.

## notes

none

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` names no tag; the card is behavior-preserving.
- [x] Assertions and commands run as written.
- [x] Observation contract not required (`architecture`).
- [x] Two files, one concept.
