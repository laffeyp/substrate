---
id: 359
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 359 — the old reference topologies go, and the old package holds only what stays

## scope

The package `src/substrate/examples/spec_references/` is removed: the ensemble, the pipeline, code synthesis and their walkthrough. `examples/ensemble/`, `examples/pipeline/` and `examples/code_synthesis/` are the examples. Of `src/substrate/examples/` there then remain the face, three modules, `manifests/` and `templates/`.

## prerequisites

- 225, 227, 231, 233, 238, 240 (the new examples' tests)
- 260, 261 (the walkthroughs page, and the old test)
- 262 (removes `scripts/gen_walkthrough_records.py`, which imports the package)
- 331, 332, 338 (the last files that named it)
- 346 to 358 (the other removals, so that the last assertion holds)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/spec_references/`, its five modules
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "What pass 4 changes in the tree above"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `best_of_n_verified.py`, `fanout_review.py` and `research_sweep.py` do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/`, the package of five modules, removed

### Edits

`git rm -r src/substrate/examples/spec_references`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "spec_references|codesynth|substrate[.]examples[.](ensemble|pipeline)" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/spec_references"'`
- `sh -c 'test "$(git ls-files src/substrate/examples | cut -d/ -f4 | sort -u | tr "\n" " ")" = "__init__.py best_of_n_verified.py fanout_review.py manifests research_sweep.py templates "'`

### Command exit codes

- `git rm -r src/substrate/examples/spec_references` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_installed_public_examples.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

`src/substrate/examples/` holds what the form says remains until pass 5, and nothing else.

## notes

This is the one removal that waits for card 262, the only card of another group built after this group's documents.

`lint-imports` runs here once for the thirteen removals: the contracts name `substrate.examples`, which stays. If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One package, one concept.
