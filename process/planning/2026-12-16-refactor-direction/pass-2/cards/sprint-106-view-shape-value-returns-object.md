---
id: 106
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 106 — ViewShape.value returns object

## scope

`ViewShape.value` in `view/definition.py` is declared to return `object`. `ANN401` finds nothing in the file.

## prerequisites

- 017 (of `events`; `view_at` returns `object`)
- 100 (a `Ctx` decodes a View's value, and no `Join` reads it raw)

Built after `readers` is merged.

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "What does not change" and §7
- `src/substrate/view/definition.py`
- `src/substrate/trigger/context.py`
- `src/substrate/record/projections/provenance.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `View`, its `make` and its `decode` do not change; pass 3 takes them.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view/definition.py`

### Edits

**`src/substrate/view/definition.py`**, line 22. Old:

```python
    def value(self) -> Any: ...
```

New:

```python
    def value(self) -> object: ...
```

### Content assertions

- `grep -q "    def value(self) -> object: \.\.\.$" src/substrate/view/definition.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --select ANN401 src/substrate/view` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view/definition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/record/test_inspect.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 16: what a View folds to may be any value, so the Protocol says `object`, and `View.decode` gives it its type.

## done criteria

`ANN401` finds nothing in `view/`.

## notes

Form §7 names this line and says that `ViewShape` is not made generic; pass 3 replaces it. Two places in the library call `value()`: `Ctx.__getitem__`, which passes it to `key.decode`, and `view_at`, which returns `object`. Each View in `view/standard.py` returns a narrower type, which fits. `Any` stays imported for the fields of `View`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
