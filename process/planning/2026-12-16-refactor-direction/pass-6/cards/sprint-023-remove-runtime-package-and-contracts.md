---
id: 023
status: pending
phase: 6
pass_kind: architecture
---

# Sprint 023 — the `runtime/` package goes; import contracts match

## scope

Remove `runtime/__init__.py` and the empty `runtime/` package. Update `FORM-substrate.md` and `pyproject.toml` so `import-linter` no longer names `substrate.runtime`, old `*.definition` paths, `topology.builder`, or `producer.embedded`.

## prerequisites

- 022

## context_files

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`
- `pyproject.toml` (layers and forbidden `source_modules` as of parent commit)
- `../standards/python-form.md` (layers)

## artifact contract

### Files removed

- `src/substrate/runtime/__init__.py`

### Files modified

- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`
- `pyproject.toml`

### Edits

`git rm src/substrate/runtime/__init__.py` and remove the `src/substrate/runtime/` directory.

**`FORM-substrate.md`:** delete the entire `runtime/` block from the target tree and every line under "### Modules that leave" that names a `runtime/` module. In "The package", keep the sentence that pass 6 removes `runtime/`.

**`pyproject.toml`:** in `tool.importlinter.contracts`:

1. **layers** — from the long layer string, remove tokens: `substrate.trigger.definition`, `substrate.predicate.definition`, `substrate.producer.definition`, `substrate.view.definition`, `substrate.topology.builder`, `substrate.topology.definition`, `substrate.runtime`, and the building-block segment `substrate.producer.embedded | ` (keep `substrate.producer.topology_producer`).

2. **forbidden `source_modules`** — remove `substrate.runtime`, `substrate.predicate.definition`, `substrate.producer.definition`, `substrate.topology.builder`, `substrate.topology.definition`, `substrate.trigger.definition`, `substrate.view.definition`, and from both `source_modules` lists that include `substrate.producer.embedded`.

### Content assertions

- `sh -c '! test -d src/substrate/runtime'`
- `sh -c '! git grep -n substrate.runtime -- pyproject.toml'`
- `sh -c '! git grep -n substrate.producer.embedded -- pyproject.toml'`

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

Cross-package: `pyproject.toml` also appears in CHUNKS docs-api-forms; this card is the authoritative contract update for removals. Card 191 asserts after this card; it does not edit the file.

## self-review checklist

- [x] Three paths in one remove step (init + FORM + pyproject); one concept (runtime package gone).