---
id: 193
status: pending
phase: 1
pass_kind: docs
---

# Sprint 193 — finish the best-of-N contracts

## scope

Finish `src/substrate/topologies/best_of_n/contracts.py`: it opens with one plain sentence that says what the module holds. No other line changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/best_of_n/contracts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No code line changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/contracts.py`

### Edits

**`src/substrate/topologies/best_of_n/contracts.py`**, lines 3–12. Old:

```
"""The shared best-of-N + correction record contract — the loop's vocabulary, in its CANONICAL home.

Moved here from coding_flow (review #61): the shared/lower loop module must not import its records
from a specific/higher consumer — that is a layering inversion and becomes a circular import the
moment coding_flow migrates onto best_of_n (the #43 refactor). Now the dependency flows one way:
best_of_n owns the contract; coding_flow, the swebench Repairer, and code_evolution all import it
from here.

Registered in `process/WORKING_AGREEMENT.md` (#22). Frozen Structs; the bus boundary validates them.
"""
```

New:

```
"""The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted."""
```

### Content assertions

- `grep -qxF "\"\"\"The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted.\"\"\"" src/substrate/topologies/best_of_n/contracts.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/best_of_n/contracts.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The module opens with its one sentence, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
