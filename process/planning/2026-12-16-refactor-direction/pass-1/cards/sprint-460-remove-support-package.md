# Sprint 460 — remove `src/substrate/_support/`

---
id: 460
status: pending
phase: 1
pass_kind: architecture
---

## scope

Remove the seven files of `src/substrate/_support/`. The checkable property: no tracked Python file imports the package, the folder holds no tracked file, every test module still imports, and the library's tree is the form's target tree.

## prerequisites

- cards 001–435 (each importer takes its names from their homes)
- 441–457 (the test folders mirror the package)
- 458 (no import contract names `substrate._support`)
- 459 (`cli/_common.py` is gone, so the tree check can pass)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree" and "Placement of the rest of `_support/`"
- `src/substrate/_support/` (`__init__.py`, `contracts.py`, `encoding.py`, `errors.py`, `kinds.py`, `limits.py`, `names.py`)

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no other file changes

## artifact contract

### Files created

- none

### Files modified

- the seven files of `src/substrate/_support/` (removed)

### Edits

**1.** Before the removal, this search finds nothing and returns 0:

```sh
sh -c '! git grep -nE "\._support([^a-zA-Z0-9_]|$)|import _support([^a-zA-Z0-9_]|$)" -- "*.py" "*.toml" "*.sh" "*.yml" ":!src/substrate/_support" ":!process"'
```

**2.** Before the removal, no file of the folder defines a name that has no other home. `FAILURE_KINDS` is the one definition left, and this returns 0 because `cli/utils.py` defines it too:

```sh
grep -q "^FAILURE_KINDS" src/substrate/cli/utils.py
sh -c '! grep -nE "^class |^def " src/substrate/_support/*.py | grep -v "def __getattr__"'
```

**3.** Remove:

```sh
git rm -r src/substrate/_support
```

### Content assertions

- `sh -c 'test -z "$(git ls-files src/substrate/_support)"'` returns 0

### Command exit codes

Each returns 0. `RUN` stands for `uv run --locked --extra dev --python 3.12`.

- `RUN ruff check src/substrate`
- `RUN mypy`
- `RUN lint-imports`
- `RUN pytest tests/test_structure.py --runxfail -k "test_library_tree_is_the_target_tree or test_test_folders_mirror_the_package or test_no_file_is_empty or test_errors_live_in_errors_modules or test_library_errors_share_the_base_class"`
- `RUN pytest --collect-only -q tests research/tests`
- `RUN pytest tests/test_public_api.py tests/test_exceptions.py tests/test_encoding.py tests/runtime tests/record`

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The folder is gone from git, every module and test imports without it, and the tree check passes.

## notes

The search spells out the end of the word because `git grep -E` on macOS does not read `\b`, and a pattern that holds it finds nothing. Seven files go in one card because the package is one thing and nothing reads it. The `__getattr__` in `limits.py` and `errors.py` (cards 021 and 034) goes with them. A `_support/` folder that stays on disk holds only `__pycache__`, which the structure test ignores. `runtime/lifecycle_events.py` and `record/` name `_support` in no docstring after cards 061–078. substrate-ui imports nothing from `_support`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] One concept; removing a folder may exceed two files.
