---
id: 022
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 022 — `runtime/external_event.py` goes

## scope

Remove the deprecated external-event implementation; `append_input` and input Producers replaced it in pass 3.

## prerequisites

- 010, 021
- 266 (`pyproject.toml` no longer names `substrate.runtime`; the commit hook runs `lint-imports`)

## artifact contract

### Files removed

- `src/substrate/runtime/external_event.py`

### Files modified

- `src/substrate/runtime/__init__.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/runtime/external_event.py`

Rewrite `src/substrate/runtime/__init__.py` so it imports nothing from the modules cards 019 and 021 delete. Delete:

```python
from .exceptions import RecordNotAtRestError
from .external_event import ExternalEvent, append_at_rest
from .run_result import CURRENT_RUNTIME, RunPhase, RunResult, RunStatus, current_record_root
```

and the matching `__all__` names. Leave a module docstring. Card 023 deletes this file.

### Content assertions

- `sh -c '! test -f src/substrate/runtime/external_event.py'`
- `sh -c '! git grep -n external_event -- src/substrate'`

After this card, `runtime/__init__.py` contains no `external_event`, `exceptions`, or `run_result` import.

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topology/at_rest.py src/substrate/topology/runtime.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
Do not pytest `tests/topology/test_composition.py` on this card: it still asserts `baseline` until card 095.

## signal contract

### Emits

- none — behavior-preserving

## notes

Deck tests-runtime retargets tests that imported `append_at_rest` from here. Card 023 deletes the emptied `__init__.py`.

## self-review checklist

- [x] One substantive module.