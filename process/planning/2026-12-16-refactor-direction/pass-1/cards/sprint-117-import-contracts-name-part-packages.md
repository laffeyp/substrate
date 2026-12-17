# Sprint 117 — the import contracts name the four part packages

```yaml
---
id: 117
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (configuration). Written against substrate `93d58d4c` as sprints 014, 045, 050, 115 and 116 leave `pyproject.toml`.

## scope

In the import-linter contracts of `pyproject.toml`, name `substrate.trigger`, `substrate.predicate`, `substrate.producer` and `substrate.view` in place of their inner modules `trigger.context`, `trigger.definition`, `predicate.definition`, `producer.definition`, `view.definition` and `view.standard`. The property to check: `lint-imports` reports 8 contracts kept, 0 broken, and `pyproject.toml` names no inner module of the four packages.

## prerequisites

- 046–048, 051–053 (each package's `__init__.py` holds its code)
- 115, 116 (`producer/failure.py` and `producer/embedded.py` are gone, so every module inside `substrate.producer` belongs to the bottom layer)
- 014, 045, 050 (the lines quoted below are as those cards and 115, 116 leave them)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml`, lines 175–183 (the comment above `[tool.importlinter]`) and the eight contracts

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `pyproject.toml`

### Invariants

- `process/signals/current.json` is not modified.
- No contract is removed or renamed; `ignore_imports` stays empty.
- Every other name stays in its list: `substrate._support`, the four root modules, `substrate.embedded`, the `record`, `topology`, `termination` and `runtime` names.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. In the comment above `[tool.importlinter]`, change one line so that it names no removed path.

   Old:

```toml
# Predicate.definition (Predicate plus the existing completed recipe) and Context are
```

   New:

```toml
# substrate.predicate (Predicate plus the existing completed recipe) and the Trigger's Ctx are
```

2. The last entry of `layers` in the contract "building blocks: preserve the mapped dependency layers" is the string that begins `"substrate._support : substrate.exceptions`. Make two replacements in that one string.

   Old, near its start:

```
substrate.bus : substrate.trigger.context : substrate.event : substrate.predicate.definition : substrate.producer.definition : substrate.record.blobstore
```

   New:

```
substrate.bus : substrate.trigger : substrate.event : substrate.predicate : substrate.producer : substrate.record.blobstore
```

   Old end of the string:

```
substrate.topology.registration : substrate.trigger.definition : substrate.view.definition : substrate.view.standard",
```

   New end of the string:

```
substrate.topology.registration : substrate.view",
```

3. In `source_modules` of the contract "core implementations remain closed to helpers and higher layers", make two replacements.

   Old:

```toml
  "substrate.trigger.context",
  "substrate.event",
  "substrate.predicate.definition",
  "substrate.producer.definition",
```

   New:

```toml
  "substrate.trigger",
  "substrate.event",
  "substrate.predicate",
  "substrate.producer",
```

   Old:

```toml
  "substrate.topology.registration",
  "substrate.trigger.definition",
  "substrate.view.definition",
  "substrate.view.standard",
]
```

   New:

```toml
  "substrate.topology.registration",
  "substrate.view",
]
```

4. In the `source_modules` line of the contract "general computation imports no adapters, concrete topologies, examples or research", and again in the `source_modules` line of the contract "production code imports no test support", make the same two replacements, each once. Both lines already hold `"substrate.producer"`, `"substrate.view"` and `"substrate.predicate"`.

   Old:

```
"substrate.predicate", "substrate.trigger.definition", "substrate.route", "substrate.trigger.context", "substrate.topology",
```

   New:

```
"substrate.predicate", "substrate.trigger", "substrate.route", "substrate.topology",
```

   Old:

```
"substrate.topology.join", "substrate.view.standard", "substrate.record.replay",
```

   New:

```
"substrate.topology.join", "substrate.record.replay",
```

### Content assertions

- `sh -c "! grep -qE 'substrate\.(predicate|producer|view|trigger)\.[a-z]|Predicate\.definition' pyproject.toml"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; parts = {'substrate.trigger', 'substrate.predicate', 'substrate.producer', 'substrate.view'}; L = c[0]['layers']; bottom = [m.strip() for m in L[-1].split(':')]; assert len(c) == 8 and len(L) == 6; assert parts <= set(bottom) and len(bottom) == 27 == len(set(bottom)); src = c[1]['source_modules']; assert parts <= set(src) and len(src) == 27 == len(set(src)) and src[-1] == 'substrate.view'; assert all(parts <= set(c[i]['source_modules']) and len(c[i]['source_modules']) == len(set(c[i]['source_modules'])) for i in (2, 3)); assert c[0]['ignore_imports'] == []"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_typed_topology.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The contracts name the four part packages and none of their inner modules, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instance T4. import-linter treats a named package as that package with everything inside it, so `substrate.view` covers `view/definition.py` and `view/standard.py` while they exist as re-exports, and the same holds for the other three.
- The counts in the second assertion: the bottom layer had 23 members at `2f3fb7fc`; sprint 014 added five and sprint 045 one; this card replaces six names with four, leaving 27. The source list of the closed-core contract follows the same arithmetic.
- Why the contracts hold: the four package files import `substrate.names`, `substrate.event`, `substrate.encoding`, each other, and, for the type checker, `substrate.route` and `substrate.topology.registration`, all bottom-layer members. Their inner modules import only their own package. Nothing in them imports `substrate.embedded`, `substrate.topology.join`, `substrate.termination.recipes` or any other name on the forbidden list.
- This card must run before sprints 122–124: once an inner module is removed, a contract that names it raises `Module '...' does not exist.` (`.venv/lib/python3.12/site-packages/importlinter/contracts/forbidden.py:178-183`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
