# Sprint 050 — the import contracts name `substrate.embedded`

```yaml
---
id: 050
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (configuration). Written against substrate `93d58d4c` as sprints 014, 045 and 049 leave it.

## scope

Add `substrate.embedded` to the import-linter contracts in `pyproject.toml` in each of the four places `substrate.producer.embedded` stands, so the module is held to the rules its code was held to at the old path. The property to check: `lint-imports` reports 8 contracts kept, 0 broken, with `substrate.embedded` on a layer of its own, in one forbidden list and in two source lists.

## prerequisites

- 049 (`src/substrate/embedded.py` exists; import-linter raises on a named source module that does not exist)
- 014, 045 (the lines quoted below are as those cards leave them)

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
- No contract is removed, renamed or loosened; no name is taken out of any list; `ignore_imports` stays empty.
- `substrate.producer.embedded` stays in all four places until sprint 116 removes the file.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. In `layers` of the contract "building blocks: preserve the mapped dependency layers", add a new entry between the fourth and the fifth, so the list has six.

   Old (the fourth entry and the start of the fifth):

```toml
  "substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes | substrate.producer.failure | substrate.installation.home | substrate.evaluation.assay_format",
  "substrate._support : substrate.exceptions :
```

   New:

```toml
  "substrate.producer.embedded | substrate.topology.join | substrate.termination.recipes | substrate.producer.failure | substrate.installation.home | substrate.evaluation.assay_format",
  "substrate.embedded",
  "substrate._support : substrate.exceptions :
```

   The fourth entry itself does not change; the fifth entry, now the sixth, continues on its one line as before.
2. In `forbidden_modules` of the contract "core implementations remain closed to helpers and higher layers", add one line.

   Old:

```toml
  "substrate.producer.embedded",
  "substrate.topology.join",
```

   New:

```toml
  "substrate.producer.embedded",
  "substrate.embedded",
  "substrate.topology.join",
```

3. In the `source_modules` line of the contract "general computation imports no adapters, concrete topologies, examples or research", and again in the `source_modules` line of the contract "production code imports no test support", make the same replacement once.

   Old:

```
"substrate.producer.embedded", "substrate.topology.join",
```

   New:

```
"substrate.producer.embedded", "substrate.embedded", "substrate.topology.join",
```

### Content assertions

- `grep -c 'substrate\.embedded' pyproject.toml` prints `4`.
- `grep -c 'substrate\.producer\.embedded' pyproject.toml` prints `4`.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; L = c[0]['layers']; assert len(c) == 8 and len(L) == 6 and L[4] == 'substrate.embedded' and L[3].startswith('substrate.producer.embedded |') and L[5].startswith('substrate._support :'); assert 'substrate.embedded' in c[1]['forbidden_modules'] and 'substrate.embedded' not in c[1]['source_modules']; assert 'substrate.embedded' in c[2]['source_modules'] and 'substrate.embedded' in c[3]['source_modules']"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/library/test_composition.py tests/test_public_api.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

`substrate.embedded` stands on its own layer between the helpers and the core, in the closed-core contract's forbidden list and in the two source lists, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instance T4.
- Why a layer of its own and not a seventh member of the fourth entry: the members of that entry are joined by `|`, which makes them independent, so none may import another; `producer/embedded.py`, a member, imports `substrate.embedded` until sprint 116 removes it. import-linter refuses one entry that mixes `|` and `:` ("Layer cannot have a mixture of independent and non-independent elements", `.venv/lib/python3.12/site-packages/importlinter/contracts/layers.py:75`). On the entry below, `substrate.embedded` may be imported by `substrate.producer.embedded` and may import the core, which is what it does: `substrate.event`, `substrate.exceptions`, `substrate.record.live`, `substrate.producer.definition`, `substrate.runtime.execution`, `substrate.topology.registration`.
- No core module imports `substrate.embedded`: its only importer is `producer/embedded.py`. So the forbidden list gains the name and the contract is kept.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
