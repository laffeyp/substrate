# Sprint 221 — finish `tests/kernel/test_errors_name_the_value.py`

---
id: 221
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_errors_name_the_value.py` imports `PRODUCER_FAILED` and `describe_error` from the modules that define them, scans the Bus at `bus/bus.py`, and opens with one sentence saying what it tests.

## prerequisites

- 002 (defines `describe_error` in `src/substrate/utils.py`)
- 012 (creates `src/substrate/event/kinds.py`)
- 033 (turns `src/substrate/bus.py` into `src/substrate/bus/bus.py`). This card follows it directly, before 034.

## context_files

- `tests/kernel/test_errors_name_the_value.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_errors_name_the_value.py`

### Invariants

- The source scan still reads the Runtime, the Bus and the Topology definition.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_errors_name_the_value.py`

### Edits

Lines 3–8, old:

```python
"""Kernel sprint 297: an error names the value it failed on (design spec §6.2).

`repr()` of an `OSError` keeps errno and the OS text and drops the path, so a session's record read
`FileNotFoundError(2, 'No such file or directory')` for a working folder no one could see. Each test
reads the text a reader of the record, or of a raised error, actually gets.
"""
```

New:

```python
"""Tests that an error, raised or written to the run record, names the value it failed on."""
```

Line 17, old:

```python
from substrate._support.kinds import PRODUCER_FAILED
```

New:

```python
from substrate.event.kinds import PRODUCER_FAILED
```

Line 23, old:

```python
from substrate._support.errors import describe_error
```

New:

```python
from substrate.utils import describe_error
```

Line 95, old:

```python
    offenders = sites_writing_a_repr(["runtime/execution.py", "bus.py", "topology/definition.py"])
```

New:

```python
    offenders = sites_writing_a_repr(
        ["runtime/execution.py", "bus/bus.py", "topology/definition.py"]
    )
```

### Content assertions

- `grep -qxF '"""Tests that an error, raised or written to the run record, names the value it failed on."""' tests/kernel/test_errors_name_the_value.py` returns 0
- `grep -qF '"bus/bus.py"' tests/kernel/test_errors_name_the_value.py` returns 0
- `sh -c '! grep -q "substrate\._support" tests/kernel/test_errors_name_the_value.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_errors_name_the_value.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_errors_name_the_value.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_errors_name_the_value.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_errors_name_the_value.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file names no `substrate._support` module, scans `bus/bus.py`, opens with its sentence, and its tests pass.

## notes

`sites_writing_a_repr` reads each path under the package folder with `read_text()`, so `"bus.py"` raises `FileNotFoundError` once the Bus is a package. From card 033 until this one, `test_no_record_site_writes_a_repr` fails.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
