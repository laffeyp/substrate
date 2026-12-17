# Sprint 014 — the import contracts name the new core modules

```yaml
---
id: 014
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: retarget (configuration). Written against substrate `2f3fb7fc` as sprints 001, 003, 004, 005 and 010 leave it.

## scope

Add `substrate.exceptions`, `substrate.limits`, `substrate.names`, `substrate.encoding` and `substrate.topology.exceptions` to the import-linter contracts in `pyproject.toml`, in each place `substrate._support` or `substrate.topology.registration` stands for the code they now hold, so the five modules are held to the rules that code was held to. The property to check: `lint-imports` reports 8 contracts kept, 0 broken, with the five names in the file.

## prerequisites

- 001, 003, 004, 005, 010 (import-linter raises on a named module that does not exist)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `pyproject.toml`, lines 175–290 (`[tool.importlinter]`)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- `pyproject.toml`

### Invariants

- `process/signals/current.json` is not modified.
- No contract is removed, renamed or loosened; no name is taken out of any list; `ignore_imports` stays empty.
- No Python file changes.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Steps

1. Line 196 is the last entry of `layers` in the contract "building blocks: preserve the mapped dependency layers". Make two insertions in that one string.

   Old start of the string:

```
  "substrate._support : substrate.bus : substrate.trigger.context :
```

   New start of the string:

```
  "substrate._support : substrate.exceptions : substrate.limits : substrate.names : substrate.encoding : substrate.bus : substrate.trigger.context :
```

   Old, later in the same string:

```
substrate.topology.definition : substrate.topology.registration :
```

   New:

```
substrate.topology.definition : substrate.topology.exceptions : substrate.topology.registration :
```

2. In `source_modules` of the contract "core implementations remain closed to helpers and higher layers" (lines 203–227), add four lines under `"substrate._support",` and one under `"substrate.topology.definition",`.

   Old:

```toml
  "substrate._support",
  "substrate.bus",
```

   New:

```toml
  "substrate._support",
  "substrate.exceptions",
  "substrate.limits",
  "substrate.names",
  "substrate.encoding",
  "substrate.bus",
```

   Old:

```toml
  "substrate.topology.definition",
  "substrate.topology.registration",
```

   New:

```toml
  "substrate.topology.definition",
  "substrate.topology.exceptions",
  "substrate.topology.registration",
```

3. Lines 252 and 259 are the `source_modules` of the contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support". In each of the two lines, make the same replacement once.

   Old:

```
"substrate._support", "substrate.producer.embedded",
```

   New:

```
"substrate._support", "substrate.exceptions", "substrate.limits", "substrate.names", "substrate.encoding", "substrate.producer.embedded",
```

   `substrate.topology` is already in both lists and covers `substrate.topology.exceptions`.

### Content assertions

- `grep -c 'substrate\.exceptions' pyproject.toml` prints `4`.
- `grep -c 'substrate\.limits' pyproject.toml` prints `4`.
- `grep -c 'substrate\.names' pyproject.toml` prints `4`.
- `grep -c 'substrate\.encoding' pyproject.toml` prints `4`.
- `grep -c 'substrate\.topology\.exceptions' pyproject.toml` prints `2`.
- `grep -c 'substrate\._support' pyproject.toml` prints `4`.
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; c = tomllib.load(open('pyproject.toml', 'rb'))['tool']['importlinter']['contracts']; assert len(c) == 8 and c[0]['ignore_imports'] == []"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 lint-imports`
- `uv run --locked --extra dev --python 3.12 ruff check .`
- `uv run --locked --extra dev --python 3.12 ruff format --check .`
- `uv run --locked --extra dev --python 3.12 mypy`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/test_public_api.py tests/kernel/test_error_hierarchy.py -q`

## observation contract

- `uv run --locked --extra dev --python 3.12 lint-imports` ends with the line `Contracts: 8 kept, 0 broken.`
- `uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py` returns 0 and its last line reads `12 of 12 records match their committed form`. No record changes by design.

## done criteria

The five module names stand in the contracts beside the names they came from, the eight contracts are kept, and every command above returns 0.

## notes

- Inventory instance T4, first part. `substrate._support` stays in all four lists until the card that removes the package (deck, remaining cards).
- Why the contracts are kept at this step: `substrate.exceptions`, `substrate.limits` and `substrate.names` import nothing from the package; `substrate.encoding` imports `substrate.limits`, `substrate.event` and `substrate.exceptions`; `substrate.topology.exceptions` imports `substrate.exceptions`. All are in the one bottom layer, whose members are joined by `:` and may import each other.
- `substrate.runtime.exceptions` (sprint 011) needs no entry: `substrate.runtime` is listed as a whole package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
