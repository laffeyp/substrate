---
id: 095
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 095 — composition namespaced without baseline

## scope

`tests/topology/test_composition.py` stops setting and asserting `baseline` on a namespaced topology copy after pass 6 removes `Topology.baseline`.

## prerequisites

- Pass 6 src removes `Topology.baseline` (deck `DECK-src.md`)

## context_files

- `tests/topology/test_composition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `test_a_namespaced_topology_is_a_part_without_a_start_or_an_end` still asserts empty `initial` and `None` termination on the namespaced copy.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_composition.py`

### Edits

**`test_a_namespaced_topology_is_a_part_without_a_start_or_an_end`:** remove `baseline={"seed": 3}` from the `running = Topology(...)` construction.

Replace:

```python
    assert (left.initial, left.termination, left.baseline) == ((), None, {})
```

with:

```python
    assert (left.initial, left.termination) == ((), None)
```

### Content assertions

- `sh -c '! git grep -n baseline tests/topology/test_composition.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_composition.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_composition.py -q` returns 0

## observation contract

None.

## self-review checklist

- [x] One file; one field removed from the type.