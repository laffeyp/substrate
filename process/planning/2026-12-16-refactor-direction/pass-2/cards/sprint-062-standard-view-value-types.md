# Sprint 062 — the standard Views name the type of their value

---
id: 062
status: pending
phase: 2
pass_kind: architecture
---

## scope

In `view/standard.py`, `PerKindLatest.value` returns `object` and `StartedCompletedCounts.value` returns the read-only mapping it builds. The checkable property: `ANN401` finds nothing in the file.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, section 7
- `src/substrate/view/definition.py`
- `src/substrate/view/standard.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- both classes still fit `ViewShape`
- both values are unchanged

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/standard.py`

### Edits

Lines 76–77, old:

```python
    def value(self) -> Any:
        return self._latest
```

New:

```python
    def value(self) -> object:
        return self._latest
```

Lines 106–107, old:

```python
    def value(self) -> Any:
        return MappingProxyType({"started": dict(self._started), "ended": dict(self._ended)})
```

New:

```python
    def value(self) -> MappingProxyType[str, dict[str, int]]:
        return MappingProxyType({"started": dict(self._started), "ended": dict(self._ended)})
```

### Content assertions

- `grep -Fq "def value(self) -> object:" src/substrate/view/standard.py` returns 0
- `grep -Fq "def value(self) -> MappingProxyType[str, dict[str, int]]:" src/substrate/view/standard.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/view/standard.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/record/test_blob_claim_check.py tests/record/test_record_read_model.py` returns 0

## rules

- 16: `MappingProxyType[str, dict[str, int]]` is the type of the value the method builds; `object` says a payload may be any value.

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both methods name their type, and the checks return 0.

## notes

Form section 7: case 4 for `PerKindLatest`, case 1 for `StartedCompletedCounts`. `list[Any]` in the buffers and the field `_latest: Any` are not findings and stay. `ViewShape.value` in `view/definition.py` is not changed here: the deck says why.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
