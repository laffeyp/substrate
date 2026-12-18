# Sprint 459 — remove `cli/_common.py`

---
id: 459
status: pending
phase: 1
pass_kind: architecture
---

## scope

Remove `src/substrate/cli/_common.py`, which only re-exports `src/substrate/cli/utils.py`. The checkable property: no tracked Python file imports it, the file is gone, and the command-line tests pass.

## prerequisites

- 101 (creates `cli/utils.py`), 102–107 and 120 (the commands), 121 (takes the last helper out, so `_common.py` only re-exports), 252 and 353 (the tests that imported it)
- 449 (the command-line tests are in `tests/cli/`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree"
- `src/substrate/cli/_common.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- `src/substrate/cli/utils.py` is not changed

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/cli/_common.py` (removed)

### Edits

**1.** Before the removal, this search finds nothing and returns 0:

```sh
sh -c '! git grep -nE "cli\._common|from \._common|from \. import .*_common|cli/_common" -- "*.py" "*.sh" "*.toml" "*.yml" "docs" "README.md" "CONTRIBUTING.md"'
```

**2.** Remove:

```sh
git rm src/substrate/cli/_common.py
```

### Content assertions

- `test ! -e src/substrate/cli/_common.py` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate/cli`
- `RUN mypy src/substrate/cli`
- `RUN pytest tests/test_structure.py --runxfail -k "cli/"`
- `RUN pytest tests/cli tests/examples/test_topology_pressure.py`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The file is gone, and the commands and their tests read `cli/utils.py` alone.

## notes

substrate-ui imports neither `substrate.cli._common` nor `substrate.cli.utils`, so no old path has to stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
