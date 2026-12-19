---
id: 081
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 081 — the face of `event/` states the two functions of card 080

## scope

`event/__init__.py` exports `recorded_kinds` and `sources_in`, which `view/`, `trigger/` and `route/` import. Every name the face has stays.

This card is built directly after card 080.

## prerequisites

- 011 (changes `event/__init__.py`)
- 080 (adds the two functions)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Package faces"
- `src/substrate/event/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The face loses no name.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/__init__.py`

### Edits

**`src/substrate/event/__init__.py`**, lines 25–26, the end of the import from `.kinds`, as card 011 leaves it. Old:

```python
    recorded_kind,
)
```

New:

```python
    recorded_kind,
    recorded_kinds,
    sources_in,
)
```

**`src/substrate/event/__init__.py`**, lines 97–98, the end of `__all__` and of the file, as card 011 leaves it and before the edit above. Old:

```python
    "recorded_kind",
]
```

New:

```python
    "recorded_kind",
    "recorded_kinds",
    "sources_in",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate import event; raise SystemExit(not {'recorded_kind', 'recorded_kinds', 'sources_in'} <= set(event.__all__))"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/event tests/test_structure.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 5: a package states its public names; code outside `event/` imports both.

## done criteria

The face of `event/` states both names.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
