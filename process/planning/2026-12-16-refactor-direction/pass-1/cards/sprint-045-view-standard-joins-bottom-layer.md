# Sprint 045 — the import contracts put `substrate.view.standard` in the bottom layer

```yaml
---
id: 045
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (configuration). Written against substrate `93d58d4c` as sprint 014 leaves `pyproject.toml`.

## scope

In the import-linter contracts of `pyproject.toml`, move `substrate.view.standard` from the layer above the definitions into the bottom layer, and from the forbidden list of the contract "core implementations remain closed to helpers and higher layers" into that contract's source list. The property to check: `lint-imports` reports 8 contracts kept, 0 broken, and `substrate.view.standard` stands in the bottom layer and in no forbidden list.

## prerequisites

- 014 (the bottom layer line and the source list are as that card leaves them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml`, the section `[tool.importlinter]` and its eight contracts

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `pyproject.toml`

### Invariants

- `process/signals/current.json` is not modified.
- No contract is removed or renamed; `ignore_imports` stays empty; no other name moves.
- The two long `source_modules` lines of the contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support" are not touched; `substrate.view.standard` stays in both.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. In `layers` of the contract "building blocks: preserve the mapped dependency layers", the fourth entry is the string that begins `"substrate.producer.embedded | substrate.topology.join`. Take one member out of it.

   Old, inside that string:

```
substrate.termination.recipes | substrate.view.standard | substrate.producer.failure
```

   New:

```
substrate.termination.recipes | substrate.producer.failure
```

2. The fifth entry of `layers` is the string that begins `"substrate._support : substrate.exceptions`. Add one member at its end.

   Old end of the string:

```
substrate.trigger.definition : substrate.view.definition",
```

   New end of the string:

```
substrate.trigger.definition : substrate.view.definition : substrate.view.standard",
```

3. In the contract "core implementations remain closed to helpers and higher layers", add one line at the end of `source_modules`.

   Old:

```toml
  "substrate.view.definition",
]
forbidden_modules = [
```

   New:

```toml
  "substrate.view.definition",
  "substrate.view.standard",
]
forbidden_modules = [
```

4. In `forbidden_modules` of the same contract, delete one line.

   Old:

```toml
  "substrate.termination.recipes",
  "substrate.view.standard",
  "substrate.producer.failure",
```

   New:

```toml
  "substrate.termination.recipes",
  "substrate.producer.failure",
```

### Content assertions

- `grep -c 'substrate\.view\.standard' pyproject.toml` prints `4`.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; L = c[0]['layers']; assert len(c) == 8 and len(L) == 5; assert 'substrate.view.standard' not in L[3] and L[4].endswith(': substrate.view.definition : substrate.view.standard'); assert c[1]['source_modules'][-1] == 'substrate.view.standard' and 'substrate.view.standard' not in c[1]['forbidden_modules']; assert c[0]['ignore_imports'] == []"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/library/test_joins.py tests/record/test_record_sources_agree.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`substrate.view.standard` is a member of the bottom layer and a source of the closed-core contract, it is in no forbidden list, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instances P2 and T4. The plan's layout puts the View part in one module, `view.py`, made "from `view/definition.py` and `view/standard.py`" (deck, "What the chunk looks like when pass 1 ends"). Sprint 046 moves the code of `view/definition.py` into `view/__init__.py`, which imports `view/standard.py`; from then on `substrate.view.definition` imports `substrate.view`, and through it `substrate.view.standard`. With the standard Views one layer up and on the forbidden list, that chain would break two contracts. This card moves the name first so that 046 and 047 keep `lint-imports` at 0.
- Why the contracts hold after this card alone: `view/standard.py` imports `substrate.event`, `substrate.names` (through `_support` until sprint 019) and `substrate.view.definition`, all members of the bottom layer, whose members are joined by `:` and may import each other. None of them imports a forbidden module.
- This is the one contract line the pass loosens by design: a core module may now reach the standard Views. Sprint 117 replaces both `view` names with `substrate.view`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
