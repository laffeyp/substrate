# Sprint 250 — finish `tests/kernel/test_typed_topology.py`

---
id: 250
status: pending
phase: 1
pass_kind: architecture
---

## scope

`tests/kernel/test_typed_topology.py` puts `context.Ctx` into the predicate module's namespace before it reads `predicate.Predicate.__value__`, and opens with one sentence saying what it tests.

## prerequisites

- The `core` card that moves the `Ctx` import in `src/substrate/predicate/definition.py` under `if TYPE_CHECKING:`. This card follows it directly.

## context_files

- `tests/kernel/test_typed_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `tests/kernel/test_typed_topology.py`

### Invariants

- The three assertions on the `Predicate` alias stay, and so does every other assertion in the file.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_typed_topology.py`

### Edits

Lines 3–13, old:

```python
"""Sprint 365 — the typed declaration pieces beside today's builder.

Proves the card's dual + observation contract:
- the four wiring mistakes are each rejected by ``mypy --strict`` (subprocess over the
  non-collected negatives module);
- one declaration runs twice and fires the judge both times (the declaration holds no run
  state: a fresh firing policy is minted per run);
- ``Topology`` / ``Fragment`` are frozen, carry the builder-form fields, derive every name, and
  the constructor refuses malformed declarations;
- the Route, Slot, external-kind, multi-kind and composition forms translate onto the builder.
"""
```

New:

```python
"""Tests the typed Topology declaration: imports, mypy checks, frozen fields and Route forms."""
```

Lines 93–95, old:

```python
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
```

New:

```python
predicate.Ctx = context.Ctx
arguments, result = get_args(predicate.Predicate.__value__)
assert get_origin(arguments[0]) is context.Ctx
assert result is bool
```

### Content assertions

- `grep -qxF '"""Tests the typed Topology declaration: imports, mypy checks, frozen fields and Route forms."""' tests/kernel/test_typed_topology.py` returns 0
- `grep -qxF 'predicate.Ctx = context.Ctx' tests/kernel/test_typed_topology.py` returns 0
- `grep -qxF 'assert get_origin(arguments[0]) is context.Ctx' tests/kernel/test_typed_topology.py` returns 0
- `grep -qxF 'assert result is bool' tests/kernel/test_typed_topology.py` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml tests/kernel/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_typed_topology.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file opens with its sentence, the alias test sets `Ctx` first, and all its tests pass.

## notes

Lines 93–95 are inside the `script` string of `test_trigger_import_orders_and_exports`, so the new line has no indent. The alias is evaluated when it is read, in the namespace of `predicate/definition.py`; with `Ctx` imported only for type checking, reading it without the new line raises `NameError`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
