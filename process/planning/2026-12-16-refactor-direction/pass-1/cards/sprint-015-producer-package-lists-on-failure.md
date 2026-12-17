# Sprint 015 — the producer package lists `on_failure`

```yaml
---
id: 015
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package's statement of its parts). Written against substrate `2f3fb7fc` as sprint 013 leaves it.

## scope

Make `src/substrate/producer/__init__.py` import `on_failure` and list it in `__all__`, so the package states all four of its public names. The property to check: `substrate.producer.__all__` is `["Producer", "Body", "ContextBody", "on_failure"]` and `substrate.producer.on_failure is substrate.on_failure`.

## prerequisites

- 013 (`on_failure` is defined in `producer/definition.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/producer/__init__.py` (6 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/producer/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- The package does not import `substrate.producer.embedded`: that module imports `substrate.runtime.execution`, and the import contract forbids the core modules any chain that reaches it.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/producer/__init__.py`

### Steps

1. Replace lines 4–6.

   Old:

```python
from .definition import Body, ContextBody, Producer

__all__ = ["Producer", "Body", "ContextBody"]
```

   New:

```python
from .definition import Body, ContextBody, Producer, on_failure

__all__ = ["Producer", "Body", "ContextBody", "on_failure"]
```

### Content assertions

- `grep -c '^__all__ = \["Producer", "Body", "ContextBody", "on_failure"\]$' src/substrate/producer/__init__.py` prints `1`.
- `sh -c "! grep -q 'embedded' src/substrate/producer/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.producer as p; assert p.__all__ == ['Producer', 'Body', 'ContextBody', 'on_failure'] and p.on_failure is substrate.on_failure and p.Producer is substrate.Producer"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_on_failure.py tests/kernel/test_declaration_state_shared.py tests/kernel/test_typed_topology.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The producer package imports and lists `on_failure`, and every command above returns 0.

## notes

- Inventory instance E5. `from substrate.producer import on_failure` is the path the two outside importers of `substrate.producer.failure` move to (deck, remaining cards); it resolves the same before and after `producer/` becomes `producer.py`.
- `Embedded`, `EmbeddedInput` and `embedded_substrate` are public names of the library but are not listed here, for the reason in the invariants; the embedded-run module leaves this package when it is collapsed (deck, Settled 10).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
