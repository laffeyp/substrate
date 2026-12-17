# Sprint 031 — the topology package states all of its parts

```yaml
---
id: 031
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: fold (the package's statement of its parts). Written against substrate `2f3fb7fc` as sprint 010 leaves it.

## scope

Make `src/substrate/topology/__init__.py` import and list the five public names of the package it leaves out today: `Join`, `Registration`, `RegistrationError`, `Budget`, `Cap`. The property to check: `substrate.topology.__all__` is nine names and each is the object `substrate` exports under that name.

## prerequisites

- 010 (`src/substrate/topology/exceptions.py` exists)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/topology/__init__.py` (7 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `src/substrate/topology/__init__.py`

### Invariants

- `process/signals/current.json` is not modified.
- The four names listed today stay, in their order.
- No other file changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/__init__.py`

### Steps

1. Replace lines 4–7.

   Old:

```python
from .builder import TopologyBuilder
from .definition import Fragment, Initial, Topology

__all__ = ["Topology", "Fragment", "Initial", "TopologyBuilder"]
```

   New:

```python
from .builder import TopologyBuilder
from .definition import Fragment, Initial, Topology
from .exceptions import RegistrationError
from .join import Join
from .registration import Budget, Cap, Registration

__all__ = [
    "Topology",
    "Fragment",
    "Initial",
    "TopologyBuilder",
    "Join",
    "Registration",
    "RegistrationError",
    "Budget",
    "Cap",
]
```

2. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/topology/__init__.py`.

### Content assertions

- `grep -c '^from .join import Join$' src/substrate/topology/__init__.py` prints `1`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.topology as t; assert len(t.__all__) == 9 and all(getattr(t, n) is getattr(substrate, n) for n in t.__all__)"` returns 0.
- `sh -c "! git grep -nE '^ *(from|import) +(substrate|\.+)\.?topology +import|^ *import substrate\.topology$' -- src/substrate"` returns 0. (No module of the library imports the package itself; each imports the submodule it needs. This is what keeps the import contract whole: see the notes.)

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/topology/test_builder_equivalence.py tests/library/test_joins.py tests/kernel/test_to_registration.py tests/kernel/test_typed_topology.py tests/kernel/test_declaration_state_shared.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The topology package imports and lists its nine public names, the eight import contracts are kept, and every command above returns 0.

## notes

- Inventory instance E4.
- The import contract puts `substrate.topology.join` one layer above `substrate.topology.definition` and `substrate.topology.registration`, and forbids the core modules any import chain that reaches it (`pyproject.toml:195-196,228-235`). The package `__init__.py` is not a member of any layer; a chain through it exists only if a core module imports `substrate.topology` itself. None does: every module of the library imports `..topology.definition`, `..topology.registration` or `..topology.join` by its own path, which is what the third content assertion checks.
- `topology/` stays a package through pass 1 (deck, Settled 2), so this file is its statement of parts until pass 6.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
