---
id: 219
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 219 — the description and declaration tests read the Topology's parts

## scope

`tests/topology/test_describe.py` takes a description from `topology.manifest(topology.bodies_for_run())`, and `tests/topology/test_typed_topology.py` reads the Routes and Triggers of a Topology from the Topology. Neither calls `to_registration()`.

## prerequisites

- 074, 153 (change `test_typed_topology.py`)
- 132 (gives the Topology `manifest` and `bodies_for_run`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/topology.py`
- `tests/topology/test_describe.py`
- `tests/topology/test_typed_topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed, and each description is the one it was.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_describe.py`
- `tests/topology/test_typed_topology.py`

### Edits

**`tests/topology/test_describe.py`**, line 43. Old:

```python
    return topology.describe(topology.to_registration())
```

New:

```python
    return topology.manifest(topology.bodies_for_run())
```

**`tests/topology/test_typed_topology.py`**, lines 249–251 before cards 074 and 153. Old:

```python
    reg = topo.to_registration()
    assert [r.slot for r in reg.routes] == ["ping"]
    assert {t.id for t in reg.triggers} == {"ponger-on-ping-pong"}
```

New:

```python
    assert [r.into.wire_name for r in topo.routes] == ["ping"]
    assert {t.id for t in topo.triggers} == {"ponger-on-ping-pong"}
```

### Content assertions

- `sh -c '! grep -n "to_registration" tests/topology/test_describe.py tests/topology/test_typed_topology.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_describe.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_describe.py tests/topology/test_typed_topology.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_describe.py tests/topology/test_typed_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: the tests ask the Topology for its parts and its description.

## done criteria

Both files pass and call no `to_registration()`.

## notes

`test_describe.py` now takes the description the way a run takes it for `RunStarted`.

`test_typed_topology.py` still tests `Fragment`, `as_fragment` and `external`, which are deprecated and stay until pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
