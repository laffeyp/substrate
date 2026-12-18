---
id: 029
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 029 — a ProducerInput is read by its fields only

## scope

`ProducerInput.__iter__`, which card 023 added so that the two callers could move one at a time, goes. This ends that parallel change.

## prerequisites

- 024 (moves `trigger_firing.py` to the fields)
- 026 (moves `run_start.py` to the fields)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2
- `src/substrate/runtime/producer_input.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No caller unpacks a `ProducerInput`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/producer_input.py`

### Edits

**`src/substrate/runtime/producer_input.py`**, the imports as card 023 leaves them. Old:

```python
from collections.abc import Iterator
from dataclasses import dataclass
```

New:

```python
from dataclasses import dataclass
```

**`src/substrate/runtime/producer_input.py`**, `ProducerInput` as card 023 leaves it. Old:

```python
    sha256: str
    copy: object

    def __iter__(self) -> Iterator[Any]:
        if self.input_blob is UNSET:
            yield {"resolved_input": self.resolved_input}
        else:
            yield {"input_blob": self.input_blob}
        yield self.sha256
        yield self.copy
```

New:

```python
    sha256: str
    copy: object
```

### Content assertions

- `sh -c '! grep -n "__iter__\|Iterator" src/substrate/runtime/producer_input.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/producer_input.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/runtime/test_input_isolation.py tests/runtime/test_robustness_ingestion.py tests/runtime/test_robustness_storage_and_cooldown.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

`ProducerInput` is four fields. The file is finished here.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
