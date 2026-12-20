---
id: 002
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 002 — the record names its error

## scope

The face of `substrate.record` names `RecordNotAtRestError`, and `substrate` takes the name from `record/exceptions.py`. Nothing in the library but `runtime/` reads the old path.

## prerequisites

- 001

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/record/__init__.py`
- `src/substrate/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` does not change.
- The order in which `substrate/__init__.py` loads the parts does not change, but for the one line that goes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/__init__.py`
- `src/substrate/__init__.py`

### Edits

Line numbers are those of the files at `de6c351f`; card 001 does not change them.

**`src/substrate/record/__init__.py`**, lines 8–9. Old:

```python
    RecordIncompleteError,
    ReplayError,
```

New:

```python
    RecordIncompleteError,
    RecordNotAtRestError,
    ReplayError,
```

**`src/substrate/record/__init__.py`**, lines 56–57. Old:

```python
    "RecordIncompleteError",
    "RecordWriter",
```

New:

```python
    "RecordIncompleteError",
    "RecordNotAtRestError",
    "RecordWriter",
```

**`src/substrate/__init__.py`**, lines 38–39. Old:

```python
    RecordIncompleteError,
    ReplayError,
```

New:

```python
    RecordIncompleteError,
    RecordNotAtRestError,
    ReplayError,
```

**`src/substrate/__init__.py`**, lines 45–47. Old:

```python
from .utils import describe_error
from .runtime.exceptions import RecordNotAtRestError
from .runtime.external_event import ExternalEvent, append_at_rest
```

New:

```python
from .utils import describe_error
from .runtime.external_event import ExternalEvent, append_at_rest
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c 'import substrate, substrate.record as record; assert substrate.RecordNotAtRestError is record.RecordNotAtRestError; assert "RecordNotAtRestError" in record.__all__'`
- `sh -c '! grep -n "runtime.exceptions" src/substrate/__init__.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/__init__.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/__init__.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/__init__.py src/substrate/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_public_api.py tests/test_structure.py tests/runtime/test_append_at_rest.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a face names the package's own errors.

## done criteria

`from substrate.record import RecordNotAtRestError` works, and the public name comes from there.

## notes

`src/substrate/__init__.py` is changed again by cards 007 and 009.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
