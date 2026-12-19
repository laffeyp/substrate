---
id: 236
status: pending
phase: 3
pass_kind: architecture
---

# Sprint 236 — `N818` is on for every errors module, and no contract names the Registration

## scope

`pyproject.toml` changes in two ways for what this group finished. No errors module is excused from `N818` any more. The import contracts no longer name `substrate.topology.registration`, so card 246 can remove the module.

## prerequisites

- 079, 157 (change `pyproject.toml`)
- 201, 205 (rename the last classes `N818` finds)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, the gate of pass 3
- `pyproject.toml`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No other module leaves a contract, and no ignore is added.

## artifact contract

### Files created

- none

### Files modified

- `pyproject.toml`

### Edits

**`pyproject.toml`**, in `per-file-ignores`, as card 079 leaves it. Old:

```toml
# These errors modules hold public names without the Error suffix until they are renamed.
"src/substrate/models/exceptions.py" = ["N818"]
"src/substrate/tools/exceptions.py" = ["N818"]
# httpx is an optional extra; the package must load without it.
```

New:

```toml
# httpx is an optional extra; the package must load without it.
```

**`pyproject.toml`**, in the fifth layer of the contract "building blocks: preserve the mapped dependency layers", a part of the line, as card 157 leaves it. Old:

```toml
substrate.topology.definition : substrate.topology.registration : substrate.topology.run_result
```

New:

```toml
substrate.topology.definition : substrate.topology.run_result
```

**`pyproject.toml`**, in `source_modules` of the contract "core implementations remain closed to helpers and higher layers", as card 157 leaves it. Old:

```toml
  "substrate.topology.definition",
  "substrate.topology.registration",
  "substrate.topology.run_result",
```

New:

```toml
  "substrate.topology.definition",
  "substrate.topology.run_result",
```

### Content assertions

- `sh -c '! grep -nE "topology\.registration|/exceptions\.py\" = " pyproject.toml'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check .` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 6: ruff holds every error name of the library to the `Error` suffix.
- 9: the contracts name the modules the library keeps.

## done criteria

Ruff and the import contracts pass with no word of an errors module or of the Registration.

## notes

The comment over the two ignores goes with the last of them, as card 016 says.

This card comes before the removal because import-linter refuses a contract that names a module which does not exist.

`tests/`, `scripts/` and `research/` keep their own `N818` until pass 5.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
