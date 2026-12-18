---
id: 099
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 099 — the face of trigger names one context

## scope

`trigger/__init__.py` no longer exports `TriggerContext`, and the test of the face's names in `tests/topology/test_typed_topology.py` expects the twelve that remain.

## prerequisites

- 097, 098 (take the name out of `bus/`, `runtime/` and `topology/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change" and §4
- `src/substrate/trigger/__init__.py`
- `tests/topology/test_typed_topology.py`, lines 39–112

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `substrate.__all__` does not change; it never held `TriggerContext`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/__init__.py`
- `tests/topology/test_typed_topology.py`

### Edits

**`src/substrate/trigger/__init__.py`**, line 6. Old:

```python
from .context import Ctx, TriggerContext
```

New:

```python
from .context import Ctx
```

**`src/substrate/trigger/__init__.py`**, the end of `__all__`. Old:

```python
    "FiringPolicy",
    "TriggerContext",
    "TriggerId",
]
```

New:

```python
    "FiringPolicy",
    "TriggerId",
]
```

**`tests/topology/test_typed_topology.py`**, lines 73–77. Old:

```python
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy", "TriggerContext", "TriggerId",
}
owners = {"Ctx": context, "TriggerContext": context, "Predicate": predicate}
```

New:

```python
expected = {
    "Trigger", "Ctx", "Predicate", "Once", "PerEvent", "PerKey", "WhileTrue",
    "Logical", "WallClock", "Cooldown", "FiringPolicy", "TriggerId",
}
owners = {"Ctx": context, "Predicate": predicate}
```

### Content assertions

- `sh -c '! git grep -n "TriggerContext" -- src/substrate tests ":!src/substrate/trigger/context.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/__init__.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/__init__.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_public_api.py tests/topology/test_typed_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the face names what code outside the package uses, and nothing outside uses the raw context.

## done criteria

Only `trigger/context.py` names `TriggerContext`.

## notes

substrate-ui imports no `TriggerContext`: `git grep -nP '\bTriggerContext\b'` over its Python files finds it under `process/` only.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
