# Sprint 104 — Finish the `inspect` and `replay` commands

---
id: 104
status: pending
phase: 1
pass_kind: architecture
---

## scope

Finish `src/substrate/cli/inspect.py` and `src/substrate/cli/replay.py`: each opens with one plain sentence and imports its helpers from `cli/utils.py`, and `inspect.py` imports its errors from `substrate.exceptions`. Verifiable property: both modules pass the structure test and the form lint.

## prerequisites

- 004 (defines `ProducerNotFound` and `SequenceOutOfRange` in `src/substrate/exceptions.py`)
- 101

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/cli/inspect.py`
- `src/substrate/cli/replay.py`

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

- `src/substrate/cli/inspect.py`
- `src/substrate/cli/replay.py`

### Steps

**1.** `src/substrate/cli/inspect.py`, line 3, old:

```python
"""`substrate inspect` (design §5.3)."""
```

new:

```python
"""Defines `substrate inspect`, which queries a run record's causes and events, or diffs two."""
```

**2.** `src/substrate/cli/inspect.py`, line 11, old:

```python
from substrate._support.errors import ProducerNotFound, SequenceOutOfRange
```

new:

```python
from substrate.exceptions import ProducerNotFound, SequenceOutOfRange
```

**3.** `src/substrate/cli/inspect.py`, line 21, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

**4.** `src/substrate/cli/replay.py`, line 3, old:

```python
"""`substrate replay` (F-CLI-2)."""
```

new:

```python
"""Defines `substrate replay`, which replays a run record at a chosen level and checks it."""
```

**5.** `src/substrate/cli/replay.py`, line 15, old:

```python
from ._common import (
```

new:

```python
from .utils import (
```

### Content assertions

- `grep -qxF 'from substrate.exceptions import ProducerNotFound, SequenceOutOfRange' src/substrate/cli/inspect.py`
- `sh -c '! grep -nE "_common|_support" src/substrate/cli/inspect.py src/substrate/cli/replay.py'`

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli/inspect.py src/substrate/cli/replay.py`
- `RUN ruff format --check src/substrate/cli/inspect.py src/substrate/cli/replay.py`
- `RUN ruff check --config ruff-form.toml src/substrate/cli/inspect.py src/substrate/cli/replay.py`
- `RUN mypy src/substrate/cli/inspect.py src/substrate/cli/replay.py`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/inspect.py or cli/replay.py"`
- `RUN pytest tests/command_line/test_command_line.py tests/command_line/test_damaged_record.py`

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
