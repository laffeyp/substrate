# Sprint 142 — `view.py` re-exports `ViewName`, and the package root takes it from there

```yaml
---
id: 142
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget. Written against substrate `76feb96b`, whose `src/` is that of `2f3fb7fc`, as cards 046, 047 and 127 leave `src/substrate/view.py` and cards 029 and 114 leave `src/substrate/__init__.py`.

## scope

Make `substrate.view` export `ViewName` explicitly, by writing its import from `substrate.names` in the redundant-alias form `ViewName as ViewName`, and change the package root to take `ViewName` from `substrate.view`. This is the first link of the chain that moves `ViewName` beside View (cards 142–152): the importers move to `substrate.view` while the name is still defined in `substrate.names`, and card 152 then moves the definition. The property to check: `substrate.view.ViewName is substrate.names.ViewName is substrate.ViewName`, and `mypy` accepts an import of `ViewName` from `substrate.view`.

## prerequisites

- 029, 114 (`src/substrate/__init__.py` reads `from .names import ViewName` and `from .view import View`)
- 127 (`src/substrate/view.py` exists, with the import quoted below)
- 141 (deck order: `names.py` is the 20-line file the `ViewName` chain starts from)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/view.py`
- `src/substrate/__init__.py`

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- `substrate.view.__all__` stays `['View', 'BufferView', 'KindBuffer', 'KindCount', 'PerKindLatest', 'StartedCompletedCounts', 'kind_buffer']`; `ViewName` is exported by the alias form, not added to the list.
- `substrate.__all__` keeps its 117 names; `"ViewName"` stays in it.
- NOTE 9 in `view.py` is not touched.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/view.py`
- `src/substrate/__init__.py`

### Steps

1. In `src/substrate/view.py`, change one import line.

   Old:

```python
from .names import ViewName, kebab
```

   New:

```python
from .names import ViewName as ViewName, kebab
```

2. In `src/substrate/__init__.py`, change one import line. It was line 78 at `2f3fb7fc`; card 029 adds lines above it, so find it by its text, which occurs once.

   Old:

```python
from .names import ViewName
```

   New:

```python
from .view import ViewName
```

3. `uv run --locked --extra dev --python 3.12 ruff format src/substrate/view.py src/substrate/__init__.py`.

### Content assertions

- `grep -c '^from .names import ViewName as ViewName, kebab$' src/substrate/view.py` prints `1`.
- `grep -c '^from .view import ViewName$' src/substrate/__init__.py` prints `1`.
- `sh -c "! grep -q 'names import ViewName' src/substrate/__init__.py"` returns 0.
- `grep -c '^from .view import' src/substrate/__init__.py` prints `3`.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate, substrate.view as v, substrate.names as n; assert v.ViewName is n.ViewName is substrate.ViewName; assert 'ViewName' not in v.__all__ and len(v.__all__) == 7; assert len(substrate.__all__) == 117 and 'ViewName' in substrate.__all__"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/view.py src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/view.py src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/view.py src/substrate/__init__.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_typed_topology.py tests/library/test_joins.py tests/record/test_record_sources_agree.py -q`

## observation contract

- No record changes by design: no View name changes, only the module a name is imported from. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

`substrate.view` exports `ViewName` explicitly, the package root imports it from there, and every command above returns 0.

## notes

- Gap C of the review; deck Settled 16 places `ViewName` in `view.py`.
- Why the alias form: `[tool.mypy]` runs strict, which turns off implicit re-export, and `view.py` defines `__all__` without `ViewName`. A probe on a three-file scratch package under mypy `--strict` (recorded in the deck, "Cards 142–153") gave `Module "pk.view" does not explicitly export attribute "N"  [attr-defined]` for `from .names import N` and no error for `from .names import N as N`. Every src importer retargeted by 143–147 runs `mypy`, so the export must be explicit from this card on.
- `src/substrate/examples/research_sweep.py` and substrate-ui (`substrate_boundary.py:49`, a test) take `ViewName` from `substrate`, which keeps it; neither changes.
- Card 152 replaces the import with the definition and drops `ViewName as ViewName` from the import line.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
