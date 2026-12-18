---
id: 186
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 186 — finish the code review topology

## scope

Finish `src/substrate/topologies/code_review/__init__.py`: it opens with one plain sentence, imports `ViewName` from the module that defines it, and lists its public names in `__all__`.

## prerequisites

- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/code_review/__init__.py`
- `src/substrate/topologies/code_review/ci_configuration.py`
- `src/substrate/view/definition.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.topologies.code_review import ci_configuration` still gives the submodule, as `tests/examples/test_topology_pressure.py` uses it.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/__init__.py`

### Edits

**`src/substrate/topologies/code_review/__init__.py`**, lines 3–20. Old:

```
"""Code review topology — N-LLM ensemble with role-distinct system prompts (Sprint 130).

Five reviewer Producers (security, performance, style, correctness, clarity) stream
critiques in parallel; a Bus-view Predicate ("≥ quorum critiques") fires a single judge
Producer (Once) that renders a verdict grounded in the critiques it saw; on the judge's
completion, cancel-all-others cancels any reviewers still running; all-completed finalises.

This is R-1's ensemble+adjudicator shape with role differentiation: the members are no longer
interchangeable candidates answering one question, they are role-specialized reviewers, and
the adjudicator is a judge that renders a typed decision citing the roles that critiqued.

Dual-mode (the §8 discipline): hand each reviewer a DeterministicResponder (CI — proves the
wiring; every kind flagged deterministic so the record's replay ceiling stays "3a") or a real
local LLM per role (walkthrough — proves the role-distinct critique claim). The cancellation
facet is demonstrated on the topology's OWN record: designate `slow_roles` that linger before
yielding, so when the fast quorum fires the judge, the lingerers are still running and become
real victims for cancel-all-others (substrate.ProducerCancelled lands for each).
"""
```

New:

```
"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""
```

**`src/substrate/topologies/code_review/__init__.py`**, lines 39–44 before the edit above. Old:

```
from ...view.definition import View
from ..._support.names import ViewName
from ...predicate.definition import completed
from ...topology.join import Join

_Body = Callable[[Any], AsyncIterator[Any]]
```

New:

```
from ...view.definition import View, ViewName
from ...predicate.definition import completed
from ...topology.join import Join

__all__ = ["DEFAULT_ROLES", "code_review_topology"]

_Body = Callable[[Any], AsyncIterator[Any]]
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/topologies/code_review/__init__.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import types; import substrate.topologies.code_review as p; from substrate.topologies.code_review import ci_configuration; assert all(hasattr(p, n) for n in p.__all__) and isinstance(ci_configuration, types.ModuleType)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/code_review/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The package lists its two public names, names no `_support` module, and the checks above exit 0.

## notes

`CRITIQUES`, `CritiquePosted` and `VerdictRendered` have no importer outside the package, so `__all__` leaves them out; they stay defined in this module. The face does not import from `ci_configuration.py`: that module imports `code_review_topology` from this package, and its function `ci_configuration` would hide the submodule of the same name that a test imports. `ci_configuration.py` already meets the form and gets no card.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
