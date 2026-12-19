---
id: 225
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 225 — the coding flow includes the best-of-N loop

## scope

`topologies/coding_flow/topology.py` and `tests/support/best_of_n_parts.py` make their Topologies with `includes=(rounds,)`, where they copied the loop's Producers, Views and Triggers one tuple at a time.

## prerequisites

- 154 (lets a Topology include others)
- 224 (exports `best_of_n_topology`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/coding_flow/topology.py`
- `src/substrate/topologies/best_of_n/topology.py`
- `src/substrate/topology/topology.py`
- `tests/support/best_of_n_parts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The parts of both Topologies and their order do not change, and neither does a record.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/coding_flow/topology.py`
- `tests/support/best_of_n_parts.py`

### Edits

**`src/substrate/topologies/coding_flow/topology.py`**, lines 18–20. Old:

```python
from ...topology.definition import Initial, Topology

from ..best_of_n import best_of_n_fragment
```

New:

```python
from ...topology.topology import Initial, Topology

from ..best_of_n import best_of_n_topology
```

**`src/substrate/topologies/coding_flow/topology.py`**, lines 109–128. Old:

```python
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(job, responders),
        validate_body=_validator_body(job, timeout, environment),
        judge_body=_judge_body(n, max_rounds),
        deterministic=deterministic,
    )
    seeder = frag.producers[0]
    return Topology(
        producers=frag.producers,
        views=frag.views,
        triggers=frag.triggers,
        initial=(Initial(seeder, None),),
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
        n=n,
        max_rounds=max_rounds,
        draft_body=_drafter_body(job, responders),
        validate_body=_validator_body(job, timeout, environment),
        judge_body=_judge_body(n, max_rounds),
        deterministic=deterministic,
    )
    seeder = rounds.producers[0]
    return Topology(
        initial=(Initial(seeder, None),),
        termination=any_of(
            threshold_count("Solved", 1),
            threshold_count("Exhausted", 1),
            quiescence(),
        ),
        includes=(rounds,),
    )
```

**`tests/support/best_of_n_parts.py`**, lines 8–11. Old:

```python
from substrate.topology.definition import Initial, Topology
from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from substrate.topologies.best_of_n import Candidate, Verdict, best_of_n_fragment
```

New:

```python
from substrate.topology.topology import Initial, Topology
from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from substrate.topologies.best_of_n import Candidate, Verdict, best_of_n_topology
```

**`tests/support/best_of_n_parts.py`**, lines 51–68, the end of the file. Old:

```python
    frag = best_of_n_fragment(
        n=n,
        max_rounds=max_rounds,
        draft_body=draft_factory(),
        validate_body=validate_factory(),
        validator_emits=tuple(validator_schemas or [Verdict]),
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
        n=n,
        max_rounds=max_rounds,
        draft_body=draft_factory(),
        validate_body=validate_factory(),
        validator_emits=tuple(validator_schemas or [Verdict]),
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

- `sh -c '! grep -nE "fragment|frag\b|\.definition" src/substrate/topologies/coding_flow/topology.py tests/support/best_of_n_parts.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/topology.py tests/support/best_of_n_parts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/topology.py tests/support/best_of_n_parts.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/best_of_n tests/topologies/coding_flow tests/examples tests/test_structure.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0

## observation contract

None beyond the tests and the records.

## rules

- 11: who composes a Topology names no part of it but the one it starts.
- 12: `includes` joins the parts, so the same three lines are not written in each composer.

## done criteria

Both Topologies include the loop, and no record changes.

## notes

Neither Topology has a Producer, View or Trigger of its own, so the order of the parts is the loop's, as before.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
