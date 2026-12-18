# Sprint 471 — substrate-ui's import contracts name the final tree

---
id: 471
status: pending
phase: 1
pass_kind: architecture
---

## scope

Two contracts in `../substrate-ui/.importlinter` forbid `substrate._support`, `substrate.cli._common` and `substrate.assay`, which do not exist. Each takes the modules that now hold what those names guarded. The checkable property: every `substrate` module the file forbids exists in the installed library, and `lint-imports` keeps all 44 contracts.

## prerequisites

- 470 (the branch, and the first commit the hook lets through)

## where this card runs

This card changes one file in `../substrate-ui` and is committed there, on the branch `pass1-run2` that card 470 cut from its HEAD. From the root of the substrate repository:

```sh
cd ../substrate-ui
git switch pass1-run2
```

Every command below runs in `../substrate-ui`.

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Layers"
- `../substrate-ui/.importlinter`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no contract is loosened, and `allow_indirect_imports` stays as it is in both

## artifact contract

### Files created

- none

### Files modified

- `../substrate-ui/.importlinter`

### Edits

Each indent in the file is one tab.

Lines 52–58, in "substrate-ui imports substrate through public names only", old:

```ini
forbidden_modules =
	substrate._support
	substrate.cli._common
	substrate.record.projections
	substrate.runtime
	substrate.topology.definition
	substrate.topology.registration
```

New:

```ini
forbidden_modules =
	substrate.cli.utils
	substrate.encoding
	substrate.exceptions
	substrate.record.projections
	substrate.runtime
	substrate.topology.definition
	substrate.topology.registration
	substrate.utils
```

Lines 68–78, in "session and product topologies import no daemon, server, seam or substrate internals", old:

```ini
forbidden_modules =
	daemon
	server
	substrate._support
	substrate.assay
	substrate.cli
	substrate.runtime
	substrate.testing_support
	substrate.topology.definition
	substrate.topology.registration
	substrate_boundary
```

New:

```ini
forbidden_modules =
	daemon
	server
	substrate.cli
	substrate.encoding
	substrate.exceptions
	substrate.runtime
	substrate.testing_support
	substrate.topology.definition
	substrate.topology.registration
	substrate.utils
	substrate_boundary
```

### Content assertions

Each returns 0.

- `sh -c '! grep -nE "substrate\.(_support|assay|cli\._common)" .importlinter'`
- `sh -c 'for m in $(grep -oE "^.substrate\.[a-z_.]+$" .importlinter | tr -d "\t" | sort -u); do uv run --project . python -c "import importlib.util, sys; sys.exit(importlib.util.find_spec(sys.argv[1]) is None)" "$m" || exit 1; done'`

### Command exit codes

- `uv run --project . lint-imports` returns 0

Commit in `../substrate-ui`, through its hook:

```sh
git add .importlinter
git commit -m "pass 1, card 471: the import contracts name substrate's final tree"
```

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both contracts name modules that exist, and `lint-imports` reports "44 kept, 0 broken."

## notes

`_support` is replaced by `exceptions`, `encoding` and `utils`, as the form replaces it in substrate's own contracts. substrate-ui imports its error classes from `substrate`, so nothing in it meets the new names. In the second contract `substrate.cli` covers `substrate.cli.utils`. import-linter does not complain of a forbidden module that does not exist, which is how `substrate.assay` stayed after the module went.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
