---
id: 309
status: pending
phase: 3
pass_kind: functional
---

# Sprint 309 — the supervisor counts only the events a Budget caps

## scope

`ProducerSupervisor._submit_all` counts an emission only when the Producer's Budget has a `Cap` for its kind. Today it counts every emission of every Producer. When a cap is exceeded does not change.

## prerequisites

- 129 (creates `producer/supervisor.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/producer/supervisor.py`
- `tests/runtime/test_runtime_liveness.py`, the test of `event_counts`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A Producer whose Budget caps a kind at `n` emits `n` events of it; at the next, its run ends with `substrate.ProducerFailed`, `error` `budget_exceeded`, axis `event_counts`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/supervisor.py`

### Edits

**`src/substrate/producer/supervisor.py`**, lines 144–149. Old:

```python
            kind = type(emission).__name__
            emitted[kind] += 1
            cap = caps.get(kind)
            if cap is not None and emitted[kind] > cap.limit:
                raise EventCapExceededError(kind, cap.limit, cap.reason)
            await self._bus.submit(producer, emission)
```

New:

```python
            kind = type(emission).__name__
            cap = caps.get(kind)
            if cap is not None:
                emitted[kind] += 1
                if emitted[kind] > cap.limit:
                    raise EventCapExceededError(kind, cap.limit, cap.reason)
            await self._bus.submit(producer, emission)
```

### Content assertions

- `grep -q "                emitted\[kind\] += 1" src/substrate/producer/supervisor.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/producer/supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/producer/supervisor.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/producer tests/runtime tests/test_structure.py` returns 0

## observation contract

### Expected runtime signals

- `substrate.ProducerFailed` with `budget_exceeded` naming the kind, the limit and the reason, for a Producer that goes over its cap (`tests/runtime/test_runtime_liveness.py`).

## rules

- 11: a count nobody reads is not kept.

## done criteria

An emission without a cap costs one look in the caps and no count.

## notes

Found by the coverage review, which timed the loop at 152 ns an emission against 105 in pass 2. The lines are pass 2's, `runtime/producer_supervisor.py:113–117`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One file, one concept.
