---
id: 220
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 220 — the builder test says what a builder lacks without the old name

## scope

`tests/topology/test_builder_equivalence.py` holds that a `TopologyBuilder` has no `run` and no `validate`, so it cannot be given to a run. It named `to_registration`, which no class will have.

## prerequisites

- 132, 148 (give the Topology `validate` and `run`)
- 213, 214, 215, 216, 218, 219 (move the other tests off the name)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topology/builder.py`
- `src/substrate/topology/topology.py`
- `tests/topology/test_builder_equivalence.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test is removed or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/topology/test_builder_equivalence.py`

### Edits

**`tests/topology/test_builder_equivalence.py`**, line 110. Old:

```python
    assert not hasattr(builder, "to_registration")
```

New:

```python
    assert not hasattr(builder, "validate")
```

### Content assertions

- `sh -c '! git grep -n "to_registration" -- tests ":(exclude)tests/topology/test_to_registration.py"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/topology/test_builder_equivalence.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/topology/test_builder_equivalence.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology/test_builder_equivalence.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: the assertion can still fail: `validate` is what a run calls first on what it is given.

## done criteria

No test names `to_registration` but the file that tests it, which card 244 removes with the method.

## notes

The first assertion holds only after cards 213, 214, 215, 216, 218 and 219, which come before this one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
