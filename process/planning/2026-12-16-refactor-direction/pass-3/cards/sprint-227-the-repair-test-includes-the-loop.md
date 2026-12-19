---
id: 227
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 227 — the repair test includes the best-of-N loop

## scope

`research/tests/swebench/solver/test_swebench_repair.py` makes its Topology with `includes=(rounds,)` from `best_of_n_topology`. Only the examples then call `best_of_n_fragment`.

## prerequisites

- 154 (lets a Topology include others)
- 224 (exports `best_of_n_topology`)
- 225, 226 (move the other callers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/best_of_n/topology.py`
- `research/tests/swebench/solver/test_swebench_repair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No test changes but for how its Topology is made.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_repair.py`

### Edits

**`research/tests/swebench/solver/test_swebench_repair.py`**, lines 13–15. Old:

```python
from substrate.topology.definition import Initial, Topology
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.best_of_n import Verdict, best_of_n_fragment
```

New:

```python
from substrate.topology.topology import Initial, Topology
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.best_of_n import Verdict, best_of_n_topology
```

**`research/tests/swebench/solver/test_swebench_repair.py`**, lines 42–61. Old:

```python
    frag = best_of_n_fragment(
        n=1,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(
            responders, spec="make f add 1", edit_context="m.py: def f"
        )(),
        validate_body=repair_validate_factory(base)(),
        validator_emits=(Verdict, AppliedPatch),
    )
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(frag.producers[0], None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
    )
```

New:

```python
    rounds = best_of_n_topology(
        n=1,
        max_rounds=max_rounds,
        draft_body=repair_drafter_factory(
            responders, spec="make f add 1", edit_context="m.py: def f"
        )(),
        validate_body=repair_validate_factory(base)(),
        validator_emits=(Verdict, AppliedPatch),
    )
    return Topology(
        initial=(Initial(rounds.producers[0], None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
        includes=(rounds,),
    )
```

### Content assertions

- `sh -c '! git grep -nE "best_of_n_fragment\(" -- src tests research ":!src/substrate/examples"'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_repair.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_swebench_repair.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: `includes` joins the parts.

## done criteria

The test includes the loop, and passes.

## notes

`src/substrate/examples/best_of_n_verified.py:118` is the last caller of the old name. Pass 4 moves it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
