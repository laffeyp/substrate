---
id: 003
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 003 — the record's readers raise the renamed errors

## scope

`record/read_model.py` and `record/projections/provenance.py` import and raise `ProducerNotFoundError`, `SequenceOutOfRangeError` and `UnsupportedFrameVersionError`. Neither file names an old error name.

## prerequisites

- 001 (adds the two shared names)
- 002 (adds `UnsupportedFrameVersionError`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/exceptions.py`
- `src/substrate/record/exceptions.py`
- `src/substrate/record/read_model.py`
- `src/substrate/record/projections/provenance.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The same condition raises the same class with the same message.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/read_model.py`
- `src/substrate/record/projections/provenance.py`

### Edits

**`src/substrate/record/read_model.py`**, lines 30–31. Old:

```python
from ..exceptions import ProducerNotFound
from .exceptions import RecordIncompleteError, UnsupportedFrameVersion
```

New:

```python
from ..exceptions import ProducerNotFoundError
from .exceptions import RecordIncompleteError, UnsupportedFrameVersionError
```

**`src/substrate/record/read_model.py`**, line 92. Old:

```python
        raise UnsupportedFrameVersion(kind, version, LIFECYCLE_SCHEMA_VERSION)
```

New:

```python
        raise UnsupportedFrameVersionError(kind, version, LIFECYCLE_SCHEMA_VERSION)
```

**`src/substrate/record/read_model.py`**, line 186. Old:

```python
            raise ProducerNotFound(
```

New:

```python
            raise ProducerNotFoundError(
```

**`src/substrate/record/projections/provenance.py`**, line 15. Old:

```python
from ...exceptions import ProducerNotFound, SequenceOutOfRange
```

New:

```python
from ...exceptions import ProducerNotFoundError, SequenceOutOfRangeError
```

**`src/substrate/record/projections/provenance.py`**, line 36. Old:

```python
            raise ProducerNotFound(f"cycle detected in ancestry at instance={exp.instance!r}")
```

New:

```python
            raise ProducerNotFoundError(f"cycle detected in ancestry at instance={exp.instance!r}")
```

**`src/substrate/record/projections/provenance.py`**, line 49. Old:

```python
        raise SequenceOutOfRange(
```

New:

```python
        raise SequenceOutOfRangeError(
```

**`src/substrate/record/projections/provenance.py`**, line 65. Old:

```python
        raise SequenceOutOfRange(f"decisions_between: a={a} > b={b}")
```

New:

```python
        raise SequenceOutOfRangeError(f"decisions_between: a={a} > b={b}")
```

### Content assertions

- `sh -c '! grep -nwE "ProducerNotFound|SequenceOutOfRange|UnsupportedFrameVersion" src/substrate/record/read_model.py src/substrate/record/projections/provenance.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/read_model.py src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/read_model.py src/substrate/record/projections/provenance.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_inspect.py tests/record/test_record_read_model.py tests/record/test_unsupported_frame_version.py tests/record/test_topology_manifest.py tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 17: one concept keeps one word; the library raises each error under one name.

## done criteria

The two modules raise the errors under the names that end in `Error`.

## notes

The tests still catch the old names, which are the same classes; card 012 moves them. `cli/inspect.py` and `conformance/record_checks.py` catch the old names and belong to the group `callers`. `provenance.py` also imports `ViewShape` and reads `view.subscription`; the group that changes the View changes those lines.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
