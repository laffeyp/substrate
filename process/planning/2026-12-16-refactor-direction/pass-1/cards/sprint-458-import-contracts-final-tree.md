# Sprint 458 — the import contracts name the final tree

---
id: 458
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `pyproject.toml`, `substrate._support` leaves the `layers` contract and the three `forbidden` contracts that name it, and `substrate.record.utils` joins the `layers` contract and the contract "core implementations remain closed to helpers and higher layers". The checkable property: no contract names `_support`, and `lint-imports` keeps all eight contracts.

## prerequisites

- 039 (the contracts name the shared modules), 078 (creates `record/utils.py`)
- every card that takes an import of `_support` out: after cards 001–435 nothing outside `src/substrate/_support/` imports it

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Layers"
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- only `substrate._support` leaves the contracts, and `ignore_imports` stays empty
- this card runs before card 460: import-linter stops with "does not exist" on a contract that names a missing module

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

Each old block is the file as card 039 leaves it.

**1.** The comment above `[tool.importlinter]`, old:

```toml
# Runtime and _support contain only core modules and are protected as complete packages.
```

New:

```toml
# Runtime contains only core modules and is protected as a complete package.
```

**2.** The fifth layer, old:

```toml
  "substrate._support : substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.runtime",
```

New:

```toml
  "substrate.bus : substrate.event : substrate.route : substrate.trigger.context : substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy : substrate.topology.builder : substrate.topology.definition : substrate.topology.registration : substrate.record.exceptions : substrate.record.blobstore : substrate.record.framing : substrate.record.inputs : substrate.record.live : substrate.record.locking : substrate.record.read_model : substrate.record.record_reader : substrate.record.record_writer : substrate.record.sidecar : substrate.record.utils : substrate.runtime",
```

**3.** In the contract "core implementations remain closed to helpers and higher layers", old:

```toml
source_modules = [
  "substrate._support",
  "substrate.exceptions",
```

New:

```toml
source_modules = [
  "substrate.exceptions",
```

Card 039 put `substrate.producer.exceptions` and `substrate.record.exceptions` further down this list; they stay.

**4.** In the same contract, old:

```toml
  "substrate.record.sidecar",
  "substrate.route",
```

New:

```toml
  "substrate.record.sidecar",
  "substrate.record.utils",
  "substrate.route",
```

**5.** In the contracts "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support", one occurrence each, old:

```toml
"substrate.record", "substrate._support", "substrate.exceptions",
```

New:

```toml
"substrate.record", "substrate.exceptions",
```

### Content assertions

Each returns 0.

- `sh -c '! grep -n "_support\b" pyproject.toml | grep -v "testing_support"'`
- `sh -c 'test "$(grep -c "substrate\.record\.utils" pyproject.toml)" = 2'`
- `uv run --locked --extra dev --python 3.12 python -c "import tomllib; from pathlib import Path; contracts = tomllib.loads(Path('pyproject.toml').read_text())['tool']['importlinter']['contracts']; assert len(contracts) == 8 and contracts[0]['ignore_imports'] == []"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The contracts name the final tree, and `lint-imports` reports eight kept and none broken.

## notes

`_support/` still exists when this card runs. A module that no contract names fails nothing, and no module imports `_support` any more, so no chain runs through it. `substrate.record.utils` is the one library module the form's "Layers" leaves out; its siblings in `record/` all sit in this layer.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
