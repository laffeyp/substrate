# Sprint 015 — `InstanceId`, `ContentHash` and `CanonicalValue` go

---
id: 015
status: pending
phase: 1
pass_kind: architecture
---

## scope

Delete the three `NewType`s `InstanceId`, `ContentHash` and `CanonicalValue` from `src/substrate/_support/names.py`. No code in `src`, `tests`, `research`, `scripts` or substrate-ui reads them. The checkable property: no Python code defines or imports any of the three.

## prerequisites

- 001

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Placement of the rest of `_support/`"
- `src/substrate/_support/names.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- every other name of `_support/names.py` stays

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/_support/names.py`

### Edits

`src/substrate/_support/names.py`, lines 7–11 as card 001 leaves them, old:

```python
__all__ = [
    "CanonicalValue",
    "ContentHash",
    "InstanceId",
    "ProducerKind",
```

New:

```python
__all__ = [
    "ProducerKind",
```

`src/substrate/_support/names.py`, lines 23–26 as card 001 leaves them, old:

```python
ViewName = _NewType("ViewName", str)
InstanceId = _NewType("InstanceId", str)
ContentHash = _NewType("ContentHash", str)
CanonicalValue = _NewType("CanonicalValue", str)
```

New:

```python
ViewName = _NewType("ViewName", str)
```

### Content assertions

- `sh -c '! grep -qE "InstanceId|ContentHash|CanonicalValue" src/substrate/_support/names.py'` returns 0
- `sh -c '! git grep -qwE "InstanceId|ContentHash|CanonicalValue" -- src tests research scripts ":!src/substrate/runtime/lifecycle_events.py"'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/_support/names.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py tests/kernel/test_routes.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The three types are gone, and the checks return 0.

## notes

The docstring of `runtime/lifecycle_events.py` names the three; the `record-runtime` group replaces that docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
