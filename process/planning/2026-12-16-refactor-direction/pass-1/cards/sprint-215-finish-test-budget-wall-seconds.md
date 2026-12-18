# Sprint 215 — finish `tests/kernel/test_budget_wall_seconds.py`

---
id: 215
status: pending
phase: 1
pass_kind: docs
---

## scope

`tests/kernel/test_budget_wall_seconds.py` opens with one sentence saying what it tests, with no sprint number.

## prerequisites

- none

## context_files

- `tests/kernel/test_budget_wall_seconds.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_budget_wall_seconds.py`

### Invariants

- No line below the module docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_budget_wall_seconds.py`

### Edits

Lines 3–22, old:

```python
"""Sprint 199 + 199a: kernel enforcement of `Budget.wall_seconds`, structured payload.

A producer_kind that declares `Budget(wall_seconds=Cap(limit=..., reason=...))` and whose
Producer runs longer than `limit` seconds trips the enforcement site inside
`Runtime._producer_task`. The async-for consumer wraps in `asyncio.wait_for`; on TimeoutError
the emitter writes `substrate.ProducerFailed` with:

    payload = {
        "producer": ref,
        "error": "budget_exceeded",          # short human tag
        "budget_exceeded": {                   # typed discrimination block
            "axis": "wall_seconds",
            "limit": <float>,
            "reason": <str from cap.reason>,
        },
    }

Downstream readers check `payload.get("budget_exceeded")` — a typed dict with three fields,
not a string prefix. Sprint 199a fold closed the KIT_DIARY 44 gap by replacing the interim
string wire form with this structured shape."""
```

New:

```python
"""Tests that a Producer over its wall-seconds Budget fails with a typed budget_exceeded block."""
```

### Content assertions

- `grep -qxF '"""Tests that a Producer over its wall-seconds Budget fails with a typed budget_exceeded block."""' tests/kernel/test_budget_wall_seconds.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_budget_wall_seconds.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_budget_wall_seconds.py` returns 0

## observation contract

Not required: `pass_kind: docs`.

## done criteria

The file opens with its sentence and its tests pass.

## notes

The history rule covers module docstrings. The assertion message on line 145 stays as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
