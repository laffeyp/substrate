---
id: 246
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 246 — the Registration's module goes

## scope

`topology/registration.py` is removed, with `Registration`, `ProducerKindReg`, `TriggerReg`, `RouteReg` and `InitialReg`. The face of `topology/` no longer names them.

## prerequisites

- 146 (changes the form's tree around the line)
- 156 (changes `topology/__init__.py`)
- 217 (removes the last import of `Budget` and `Cap` from the module)
- 236 (takes the module out of the import contracts)
- 244, 245 (remove the last readers)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, pass 3, the row of `Registration`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `src/substrate/topology/registration.py`
- `src/substrate/topology/__init__.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `from substrate.topology import Budget, Cap, Topology` keeps working.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/topology/__init__.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Files removed

- `src/substrate/topology/registration.py`

### Edits

`git rm src/substrate/topology/registration.py`

**`src/substrate/topology/__init__.py`**, lines 3–29, as card 156 leaves the file, the rest of the file. Old:

```python
"""Topology, the arrangement of the parts, with its run, its Join and its deprecated forms."""

from ..producer.producer import Budget, Cap
from .builder import TopologyBuilder
from .join import Join
from .registration import InitialReg, ProducerKindReg, Registration, RouteReg, TriggerReg
from .run_result import RunResult, current_record_root
from .runtime import RunOptions
from .topology import Fragment, Initial, Topology

__all__ = [
    "Topology",
    "Initial",
    "Join",
    "RunOptions",
    "RunResult",
    "current_record_root",
    "Budget",
    "Cap",
    "Fragment",
    "InitialReg",
    "ProducerKindReg",
    "Registration",
    "RouteReg",
    "TopologyBuilder",
    "TriggerReg",
]
```

New:

```python
"""Topology, the arrangement of the parts, with its run, its Join and its deprecated forms."""

from ..producer.producer import Budget, Cap
from .builder import TopologyBuilder
from .join import Join
from .run_result import RunResult, current_record_root
from .runtime import RunOptions
from .topology import Fragment, Initial, Topology

__all__ = [
    "Topology",
    "Initial",
    "Join",
    "RunOptions",
    "RunResult",
    "current_record_root",
    "Budget",
    "Cap",
    "Fragment",
    "TopologyBuilder",
]
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree, as card 146 leaves it. Old:

```
    join.py
    registration.py
    run_result.py
```

New:

```
    join.py
    run_result.py
```

### Content assertions

- `sh -c '! git grep -nP "topology\.registration|from \.registration|\bRegistration\b|ProducerKindReg|TriggerReg|RouteReg|InitialReg" -- "*.py" pyproject.toml docs/api.md ":(exclude)process" ":(exclude)docs/specs" ":(exclude)docs/proof"'`
- `test ! -e src/substrate/topology/registration.py`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topology/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topology tests/runtime tests/producer tests/cli tests/test_structure.py tests/test_public_api.py` returns 0

Then, from the root of `../substrate-ui`, which runs on an installed copy of substrate:

```sh
bash scripts/install-local-substrate.sh
uv run --project . lint-imports
uv run --project . python scripts/gen_kinds.py --check
uv run --project . python scripts/check_names.py
uv run --project . python scripts/check_private_imports.py
uv run --project . python -m pytest tests/orchestration/session tests/orchestration/prompts tests/orchestration/drivers -q -p no:cacheprovider
```

Each returns 0. Nothing is committed there.

## observation contract

None; the card removes code that nothing reads.

## rules

- 5: the face names what the package holds.
- 11: the Topology is the one form of a topology.

## done criteria

The library has no Registration, and substrate-ui works with the substrate that has none.

## notes

The plan's row: "Removed; the Bus and the run read the Topology's parts directly". `Registrable` went in card 156 and the class's `NOTE`, comment 2, with it.

`git grep -E` on this machine does not read `\b`, so the first assertion uses `-P`. `RegistrationError` does not match `\bRegistration\b`. The assertion reads Python files and the two named ones, because `models/tokenizers/claude-tokenizer.json` holds the word as a token.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and one line of the form, one concept.
