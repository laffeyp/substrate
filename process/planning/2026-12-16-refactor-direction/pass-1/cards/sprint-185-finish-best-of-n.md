---
id: 185
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 185 — finish the best-of-N topology

## scope

Finish `src/substrate/topologies/best_of_n/__init__.py` and `src/substrate/topologies/best_of_n/contracts.py`: each opens with one plain sentence, and `__init__.py` imports `ViewName` from the module that defines it.

## prerequisites

- the `core` card that defines `ViewName` in `src/substrate/view/definition.py` (block 001–060)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/best_of_n/contracts.py`
- `src/substrate/view/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `__all__` of the package does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/best_of_n/contracts.py`

### Edits

**`src/substrate/topologies/best_of_n/__init__.py`**, lines 3–27. Old:

```
"""best_of_n — the reusable best-of-N + correction loop (Wave-0 shared sub-topology).

Generalizes coding_flow's pattern: a seeder fans out N Drafts; each Candidate is validated by a
CALLER-SUPPLIED validator; when a round's N verdicts land, a judge selects the passing candidate
(-> Solved), feeds every failure back into a fresh round (-> N Drafts), or gives up (-> Exhausted).
The only model work on the DRAFT side is the drafter.

The validator is CODE by default — a gate, the SEARCH/REPLACE applier — never a model grading its
OWN work (the coding consumers: coding_flow, the swebench Repairer, code_evolution). The one
sanctioned exception is an INDEPENDENT judge: a model of a DISJOINT family from the drafter, for
prose/design where no mechanical check exists (finding #42, used by the program's
`best_of_n_verified` application). "Never a model" is about SELF-grading; a disjoint-family judge
is not self-grading. `Verdict.source` names which it was — `"gate"` / `"check"` / `"model"` — so a
reader can tell a real process exit from a model's 0/1 proxy (field added).

The shared 3-consumer contract (Draft / Candidate / Verdict / Solved / Exhausted, reused from
coding_flow per WORKING_AGREEMENT) lives in ONE place so the loop's currency / determinism
invariants cannot diverge across coding_flow, the swebench Repairer, and code_evolution (KIT_DIARY
finding 12). The CALLER supplies the drafter + validator FACTORIES (the work) and may override the
judge (terminal policy), the validator's extra schemas, and the termination.

coding_flow's migration onto this module is a later behavior-preserving refactor (#43); it is
untouched now — there are at most two copies of the wiring (coding_flow's original + this
canonical), never three.
"""
```

New:

```
"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""
```

**`src/substrate/topologies/best_of_n/__init__.py`**, lines 42–43 before the edit above. Old:

```
from ...view.definition import View
from ..._support.names import ViewName
```

New:

```
from ...view.definition import View, ViewName
```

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

- `sh -c '! grep -q "_support" src/substrate/topologies/best_of_n/__init__.py'`
- `grep -qx 'from ...view.definition import View, ViewName' src/substrate/topologies/best_of_n/__init__.py`
- `grep -qxF "\"\"\"The best-of-N loop's event kinds: Draft, Candidate, Verdict, Solved and Exhausted.\"\"\"" src/substrate/topologies/best_of_n/contracts.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/contracts.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/best_of_n/__init__.py or topologies/best_of_n/contracts.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_best_of_n.py tests/agents/patterns/test_best_of_n_fragment.py tests/agents/patterns/test_best_of_n_join.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

Both modules open with their one sentence, the package names no `_support` module, and the checks above exit 0.

## notes

None.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
