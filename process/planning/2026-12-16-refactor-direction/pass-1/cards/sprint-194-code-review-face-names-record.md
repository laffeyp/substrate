---
id: 194
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 194 — the code review face names `RECORD`

## scope

Make `src/substrate/topologies/code_review/ci_configuration.py` import `DEFAULT_ROLES` and `code_review_topology` from `.topology` instead of from the package, and make `src/substrate/topologies/code_review/__init__.py` import `RECORD` from it and list it in `__all__`.

## prerequisites

- 186 (creates `src/substrate/topologies/code_review/topology.py` and the face)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/topologies/code_review/__init__.py`
- `src/substrate/topologies/code_review/ci_configuration.py`
- `src/substrate/topologies/code_review/topology.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.topologies.code_review import ci_configuration` still gives the submodule: the face does not import the function of that name.
- `RECORD` and `ci_configuration` still import from `substrate.topologies.code_review.ci_configuration`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topologies/code_review/ci_configuration.py`
- `src/substrate/topologies/code_review/__init__.py`

### Edits

**`src/substrate/topologies/code_review/ci_configuration.py`**, lines 12–14. Old:

```
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.code_review import DEFAULT_ROLES, code_review_topology
from substrate.topology.definition import Topology
```

New:

```
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topology.definition import Topology

from .topology import DEFAULT_ROLES, code_review_topology
```

**`src/substrate/topologies/code_review/__init__.py`**, lines 5–7 as card 186 leaves it. Old:

```
from .topology import DEFAULT_ROLES, code_review_topology

__all__ = ["DEFAULT_ROLES", "code_review_topology"]
```

New:

```
from .ci_configuration import RECORD
from .topology import DEFAULT_ROLES, code_review_topology

__all__ = ["DEFAULT_ROLES", "RECORD", "code_review_topology"]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import types; import substrate.topologies.code_review as p; assert all(hasattr(p, n) for n in p.__all__) and isinstance(p.ci_configuration, types.ModuleType) and p.RECORD is p.ci_configuration.RECORD"`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.code_review.ci_configuration import RECORD, ci_configuration; assert RECORD.is_dir() and ci_configuration()"`
- `uv run --locked --extra dev --python 3.12 python -c "from substrate.topologies.code_review.topology import code_review_topology"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/ci_configuration.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/code_review/ci_configuration.py or topologies/code_review/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py tests/examples/test_examples_are_declarations.py tests/examples/test_topology_pressure.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

The face names `RECORD`, the three modules import in any order, and the checks above exit 0.

## notes

No cycle forms. Whichever module is asked for first, Python runs `code_review/__init__.py`, which loads `ci_configuration.py`, which loads `topology.py`; `topology.py` imports nothing from `code_review`, so each finishes in turn. The three assertions start from each of the three modules. `scripts/gen_topology_records.py:34` is the importer of `RECORD` outside the package and the tests. Its other name, the function `ci_configuration`, bears its module's name, so the face leaves it out (rule 5).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
