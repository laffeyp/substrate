---
id: 307
status: pending
phase: 3
pass_kind: functional
---

# Sprint 307 — only a resumed run looks for the Producer it waits for

## scope

`Runtime._write_until_done` compares a message with the awaited Producer only while a Producer is awaited. Today it does so for every message of every run. When a run asks its policy does not change.

## prerequisites

- 134, 138, 147 (write `topology/runtime.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/runtime.py`
- `tests/topology/test_runtime.py`, the three tests that resume a run

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A run resumed with a Producer does not ask its policy before that Producer has emitted or ended.
- Every other run asks its policy after each message.
- `Runtime._flush_scheduled` keeps its name; `testing_support/runtime_faults.py` replaces it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/runtime.py`

### Edits

**`src/substrate/topology/runtime.py`**, lines 339–344. Old:

```python
                bus.process(message)
                self._flush_scheduled()
                if _is_emission_or_end_of(self._awaited_instance, message):
                    self._awaited_instance = None
                if self._awaited_instance is None:
                    terminator.consult(bus.last_event)
```

New:

```python
                bus.process(message)
                self._flush_scheduled()
                awaited = self._awaited_instance
                if awaited is not None and not _is_emission_or_end_of(awaited, message):
                    continue
                self._awaited_instance = None
                terminator.consult(bus.last_event)
```

**`src/substrate/topology/runtime.py`**, line 366. Old:

```python
def _is_emission_or_end_of(instance: str | None, message: Message) -> bool:
```

New:

```python
def _is_emission_or_end_of(instance: str, message: Message) -> bool:
```

### Content assertions

- `grep -q "def _is_emission_or_end_of(instance: str, message: Message) -> bool:" src/substrate/topology/runtime.py`
- `grep -q "if awaited is not None and not _is_emission_or_end_of(awaited, message):" src/substrate/topology/runtime.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/producer/test_input_producer.py tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- A run paused for an `Approved` and resumed with the Producer that emits it records `Drafted`, `Approved`, `Published` and is finalised; resumed with an input that cannot be recorded, it ends on `substrate.InputBuildFailed` and `substrate.TerminationMatched`, paused again (`tests/topology/test_runtime.py`).

## rules

- 14: the case that waits leaves first, and the main path is not nested.
- 16: `_is_emission_or_end_of` takes a name that is there, not one that may be.

## done criteria

A run that was not resumed with a Producer makes no such comparison.

## notes

The comparison takes 0.1 µs for each message. `_flush_scheduled` is called for each message in pass 2 too, so it stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
