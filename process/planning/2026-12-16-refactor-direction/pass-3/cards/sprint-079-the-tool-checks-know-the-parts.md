---
id: 079
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 079 — the tool checks hold the parts to their new form

## scope

`pyproject.toml` changes in three ways for the modules this group finished. The import contracts name `producer/producer.py`, `view/view.py`, `predicate/predicate.py` and `trigger/trigger.py` beside the old paths, and the comment over them names the Predicate's new module. A new contract keeps file, network and clock modules out of the parts that only declare. `N818` is no longer ignored for `producer/exceptions.py`.

## prerequisites

- 016 (changes `pyproject.toml`)
- 062 (renames the two errors)
- 061, 064, 067, 073 (create the four modules)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "The code inside the files", pass 3
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No contract loses a module.
- The `N818` ignores for `models/exceptions.py` and `tools/exceptions.py` stay until their classes are renamed.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, the `N818` ignores as card 016 leaves them. Old:

```toml
"src/substrate/producer/exceptions.py" = ["N818"]
"src/substrate/models/exceptions.py" = ["N818"]
```

New:

```toml
"src/substrate/models/exceptions.py" = ["N818"]
```

**`pyproject.toml`**, line 214 at `8a53e53c`, in the comment over the import contracts. Old:

```toml
# Predicate.definition (Predicate plus the existing completed recipe) and Context are
```

New:

```toml
# Predicate.predicate (Predicate plus the existing completed recipe) and Context are
```

**`pyproject.toml`**, in the fifth layer of the contract "building blocks: preserve the mapped dependency layers", a part of the line. Old:

```toml
substrate.trigger.definition : substrate.predicate.definition : substrate.producer.definition : substrate.producer.exceptions : substrate.view.definition : substrate.termination.policy
```

New:

```toml
substrate.trigger.definition : substrate.trigger.trigger : substrate.predicate.definition : substrate.predicate.predicate : substrate.producer.definition : substrate.producer.producer : substrate.producer.exceptions : substrate.view.definition : substrate.view.view : substrate.termination.policy
```

**`pyproject.toml`**, in `source_modules` of the contract "core implementations remain closed to helpers and higher layers". Old:

```toml
  "substrate.predicate.definition",
  "substrate.producer.definition",
```

New:

```toml
  "substrate.predicate.definition",
  "substrate.predicate.predicate",
  "substrate.producer.definition",
  "substrate.producer.producer",
```

**`pyproject.toml`**, the end of the same list. Old:

```toml
  "substrate.trigger.definition",
  "substrate.view.definition",
]
```

New:

```toml
  "substrate.trigger.definition",
  "substrate.trigger.trigger",
  "substrate.view.definition",
  "substrate.view.view",
]
```

**`pyproject.toml`**, a part of the `source_modules` line of two contracts, "general computation imports no adapters, concrete topologies, examples or research" and "production code imports no test support". The old text stands once in each, and both change. Old:

```toml
"substrate.predicate", "substrate.trigger.definition", "substrate.route"
```

New:

```toml
"substrate.predicate", "substrate.trigger.definition", "substrate.trigger.trigger", "substrate.route"
```

**`pyproject.toml`**, before the contract "general computation imports no adapters, concrete topologies, examples or research". Old:

```toml
[[tool.importlinter.contracts]]
name = "general computation imports no adapters, concrete topologies, examples or research"
```

New:

```toml
[[tool.importlinter.contracts]]
name = "the parts that only declare import no file, network or clock module"
type = "forbidden"
source_modules = [
  "substrate.event",
  "substrate.predicate",
  "substrate.producer.producer",
  "substrate.route",
  "substrate.termination",
  "substrate.trigger.context",
  "substrate.trigger.trigger",
  "substrate.view",
]
forbidden_modules = [
  "datetime",
  "http",
  "io",
  "os",
  "pathlib",
  "shutil",
  "socket",
  "ssl",
  "tempfile",
  "time",
  "urllib",
]
allow_indirect_imports = true

[[tool.importlinter.contracts]]
name = "general computation imports no adapters, concrete topologies, examples or research"
```

### Content assertions

- `sh -c '! grep -n "substrate/producer/exceptions.py" pyproject.toml'`
- `sh -c 'test "$(grep -c "substrate.trigger.trigger" pyproject.toml)" -eq 5'`
- `grep -q '^name = "the parts that only declare import no file, network or clock module"$' pyproject.toml`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: ruff holds the names of the part's errors to the `Error` suffix.
- 9: the new modules stand in the layers their old paths stand in.
- 18: the contract keeps input and output out of the code that decides.

## done criteria

`lint-imports` and `ruff check` pass with the new modules, the new contract and one ignore fewer.

## notes

The new contract reads direct imports only: every part reaches `encoding.py` or `utils.py`, and what those import is not the part's doing. It was tried, on a small file typed for the purpose, against the modules as they are now under their old names: it holds, and a control contract over `substrate.record` fails.

`producer/producer.py`, `trigger/context.py` and `trigger/trigger.py` are named one by one because their packages also hold, or will hold, code that runs: `producer/embedded.py` reads files, and `Firing`, which goes into the Trigger, reads a clock. The group `run` adds the Topology's declaring module to the list when it has made it.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
