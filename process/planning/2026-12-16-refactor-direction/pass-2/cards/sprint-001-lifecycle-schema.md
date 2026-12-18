---
id: 001
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 001 — one function writes a lifecycle schema

## scope

`event/kinds.py` gains `lifecycle_schema(kind)`, which returns `f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"`. The face of `event/` exports it and `RESERVED_PREFIX`, the two names of `kinds.py` that code outside `event/` is about to use.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, §2 and §6
- `src/substrate/event/kinds.py`
- `src/substrate/event/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The twelve kinds and the two versions keep their values.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/event/kinds.py`
- `src/substrate/event/__init__.py`

### Edits

**`src/substrate/event/kinds.py`**, lines 42–43, the end of the file. Old:

```python
def is_reserved(kind: str) -> bool:
    return kind.startswith(RESERVED_PREFIX)
```

New:

```python
def is_reserved(kind: str) -> bool:
    return kind.startswith(RESERVED_PREFIX)


def lifecycle_schema(kind: str) -> str:
    return f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"
```

**`src/substrate/event/__init__.py`**, in the import from `.kinds`. Old:

```python
    PRODUCER_STARTED,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    is_reserved,
)
```

New:

```python
    PRODUCER_STARTED,
    RESERVED_PREFIX,
    RUN_FINALISED,
    RUN_STARTED,
    TERMINATION_MATCHED,
    TRIGGER_FIRED,
    VOCAB_VERSION,
    is_reserved,
    lifecycle_schema,
)
```

**`src/substrate/event/__init__.py`**, the end of `__all__`. Old:

```python
    "PRODUCER_STARTED",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "is_reserved",
]
```

New:

```python
    "PRODUCER_STARTED",
    "RESERVED_PREFIX",
    "RUN_FINALISED",
    "RUN_STARTED",
    "TERMINATION_MATCHED",
    "TRIGGER_FIRED",
    "VOCAB_VERSION",
    "is_reserved",
    "lifecycle_schema",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "from substrate.event import RUN_STARTED, lifecycle_schema; raise SystemExit(lifecycle_schema(RUN_STARTED) != 'substrate.RunStarted@1')"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/event/kinds.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/event/kinds.py src/substrate/event/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/event` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: one function knows how a lifecycle schema is written, `return f"{kind}@{LIFECYCLE_SCHEMA_VERSION}"`.
- 16: the version has one home, read by `lifecycle_schema`.

## done criteria

`lifecycle_schema` exists and the face of `event/` exports it.

## notes

The form names the function and its module. The places that write the string out are `bus/bus.py:236`, `external_event.py:121,124,131,143`, `payload_resolution.py:44,51,99` and `run_terminator.py:72,88`; cards 019, 020 and 021 turn them into calls. `event/kinds.py` is finished here.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
