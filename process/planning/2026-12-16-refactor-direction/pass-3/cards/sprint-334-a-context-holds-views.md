---
id: 334
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 334 — a Trigger's context finds its Views and Slots without `ViewShape` or a wasted name

## scope

`trigger/context.py` gets every change it needs in this deck. `Ctx` types the Views it is given as `View[Any]`, the part itself, and not as `ViewShape`. A context without a namespace finds a View or a Slot under the name it was given, and builds no other name first.

## prerequisites

- none

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/trigger/context.py`
- `src/substrate/trigger/firing.py`
- `tests/trigger/test_context.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A context reads the same View and the same Slot as before, with a namespace and without.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/trigger/context.py`

### Edits

**`src/substrate/trigger/context.py`**, line 16. Old:

```python
    from ..view.view import View, ViewShape
```

New:

```python
    from ..view.view import View
```

**`src/substrate/trigger/context.py`**, line 24. Old:

```python
        views: Mapping[str, ViewShape],
```

New:

```python
        views: Mapping[str, View[Any]],
```

**`src/substrate/trigger/context.py`**, lines 58–60. Old:

```python
    def _held_name(self, wire_name: str, held: Mapping[str, Any]) -> str:
        own = f"{self._namespace}-{wire_name}"
        return own if self._namespace is not None and own in held else wire_name
```

New:

```python
    def _held_name(self, wire_name: str, held: Mapping[str, Any]) -> str:
        if self._namespace is None:
            return wire_name
        own = f"{self._namespace}-{wire_name}"
        return own if own in held else wire_name
```

### Content assertions

- `sh -c '! git grep -nw ViewShape -- src/substrate/trigger'`
- `grep -q "views: Mapping\[str, View\[Any\]\]," src/substrate/trigger/context.py`
- `grep -q "if self._namespace is None:" src/substrate/trigger/context.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/trigger/context.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/trigger tests/topology/test_composition.py tests/test_structure.py` returns 0

## observation contract

None beyond the tests. `tests/trigger/test_context.py` reads a View and a Slot without a namespace, from a namespace that has its own, and from one that has only the shared ones.

## rules

- 12 and 16: the type is the one `trigger/firing.py:56` already gives the same mapping.
- 14: the case that needs no work returns first.

## done criteria

No part but the View's own module names `ViewShape`, and a read outside a namespace builds no string.

## notes

The open Bus holds `view.for_new_run()` for each declared View and passes that mapping to `Firing.answer`, which builds the `Ctx`. No projection of the old form reaches it.

Each read of a View or a Slot in a Trigger's `when` or `input` calls `_held_name`. Timed alone, without a namespace, the old body takes 71 ns and the new one 29 ns.

Both changes are in one card because a file gets one card that makes every change it needs (checklist B2).

## self-review checklist

- [x] Scope is bounded and names what can be checked.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file.
