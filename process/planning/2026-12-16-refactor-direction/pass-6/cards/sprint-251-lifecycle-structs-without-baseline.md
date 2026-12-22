---
id: 251
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 251 — lifecycle structs without RunStarted baseline

## scope

`tests/event/test_lifecycle_structs.py` drops `baseline` from the `RunStarted` dict fixtures and struct constructions so byte-identical encoding tests match `RunStarted` after pass 6 removes the field from `event/lifecycle.py`.

## prerequisites

- Pass 6 card 008 (`RunStarted` no longer carries `baseline`, deck `DECK-src.md`).

## context_files

- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/standards/python-form.md`
- `/Users/peterlaffey/Documents/Claude/Projects/Agent Orchestration/sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-6/cards/sprint-008-run-started-without-baseline.md`
- `src/substrate/event/lifecycle.py`
- `tests/event/test_lifecycle_structs.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every parametrized lifecycle kind case still runs; coverage of `LIFECYCLE_KINDS` is unchanged.

## artifact contract

### Files created

- none

### Files modified

- `tests/event/test_lifecycle_structs.py`

### Edits

**`tests/event/test_lifecycle_structs.py`**, function `_manifest()`. Delete the line:

```python
        "baseline": None,
```

### Content assertions

- `sh -c '! git grep -n baseline tests/event/test_lifecycle_structs.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/event/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/event/test_lifecycle_structs.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event/test_lifecycle_structs.py -q` returns 0

## observation contract

None.

## rules

- 16: `RunStarted` no longer stores `baseline`; decode of old records still ignores extra keys (card 008).
- 21: tests still compare public lifecycle Struct encoding to canonical dict bytes.

## done criteria

The module names no `baseline` and all lifecycle struct tests pass on pass-6 `RunStarted`.

## notes

S5 overflow (deck `DECK-tests-other.md`). The prior G0 row missed this coupling to card 008.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] Signal contract: none — behavior-preserving.
- [x] Artifact contract is gradable.
- [x] One file, one concept.