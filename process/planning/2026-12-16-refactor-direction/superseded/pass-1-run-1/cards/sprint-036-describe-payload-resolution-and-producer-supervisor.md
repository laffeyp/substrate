# Sprint 036 — `runtime/payload_resolution.py` and `runtime/producer_supervisor.py` open with one plain sentence

```yaml
---
id: 036
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `2f3fb7fc`.

## scope

Replace the module docstring of `src/substrate/runtime/payload_resolution.py` (8 lines) and of `src/substrate/runtime/producer_supervisor.py` (18 lines) with one plain sentence each. The property to check: each docstring is one line and cites no stage, sprint, section mark, round, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/runtime/payload_resolution.py`, lines 1–12
- `src/substrate/runtime/producer_supervisor.py`, lines 1–22

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/runtime/payload_resolution.py`
- `src/substrate/runtime/producer_supervisor.py`

### Steps

1. In `src/substrate/runtime/payload_resolution.py`, replace lines 3–10 (from `"""Payload resolution: how a message the Bus took off its inbox becomes a frame's kind, schema,` to the line that ends `` `RecordWriter.put_blob`.""" ``) with this one line:

```python
"""How a message off the Bus inbox becomes a frame: its kind, schema, producer and payloads."""
```

2. In `src/substrate/runtime/producer_supervisor.py`, replace lines 3–20 (from `"""The ProducerSupervisor: the Producer tasks, their budgets, and cancellation.` to the line holding only `"""`) with this one line:

```python
"""The ProducerSupervisor: the Producer tasks of a run, their budgets, and their cancellation."""
```

### Content assertions

- `grep -cF '"""How a message off the Bus inbox becomes a frame: its kind, schema, producer and payloads."""' src/substrate/runtime/payload_resolution.py` prints `1`.
- `grep -cF '"""The ProducerSupervisor: the Producer tasks of a run, their budgets, and their cancellation."""' src/substrate/runtime/producer_supervisor.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'stage [0-9]|sprint [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/runtime/payload_resolution.py src/substrate/runtime/producer_supervisor.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_robustness_ingestion.py tests/kernel/test_budget.py tests/kernel/test_cancel_producer.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open with the sentence given, and every command above returns 0.

## notes

- Inventory instances D18 and D19.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
