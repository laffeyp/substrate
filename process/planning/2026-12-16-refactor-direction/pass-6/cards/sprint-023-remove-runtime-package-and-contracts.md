---
id: 023
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 023 — the `runtime/` package goes

## scope

Remove `runtime/__init__.py` and the empty `runtime/` package. Update `FORM-substrate.md`. Card 266 already dropped the import-linter tokens; this card does not edit `pyproject.toml`.

## prerequisites

- 019, 021, 022

## context_files

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`
- `src/substrate/runtime/__init__.py` as card 022 leaves it
- `../standards/python-form.md` (layers)

## artifact contract

### Files removed

- `src/substrate/runtime/__init__.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`

### Edits

`git rm src/substrate/runtime/__init__.py` and remove the `src/substrate/runtime/` directory.

**`FORM-substrate.md`:** delete the entire `runtime/` block from the target tree and every line under "### Modules that leave" that names a `runtime/` module. In "The package", keep the sentence that pass 6 removes `runtime/`.

Do not edit `pyproject.toml`. Card 266 already dropped those tokens.

### Content assertions

- `sh -c '! test -d src/substrate/runtime'`
- `sh -c '! git grep -n substrate.runtime -- src/substrate'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py` returns 0

## signal contract

### Emits

- none — behavior-preserving

## rules

- 11: delete unused package.

## notes

Cross-package: `pyproject.toml` is card 266. Card 191 asserts after 266; it does not edit the file.

## self-review checklist

- [x] Two paths (init + FORM); one concept (runtime package gone). Pyproject is 266.