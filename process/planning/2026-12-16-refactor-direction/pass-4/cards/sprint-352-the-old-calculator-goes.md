---
id: 352
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 352 — the old calculator example goes

## scope

The package `src/substrate/examples/tool_loop/` is removed: its face, `calculator.py` with `walkthrough_model_step`, and its record. `examples/tool_loop/` is the example.

## prerequisites

- 199, 200, 201, 202 (the new example, its record and its tests)
- 203, 204 (the tests' own scripted loop, and the old name map)
- 332 (the last file that imported the old module)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/tool_loop/__init__.py`
- `src/substrate/examples/tool_loop/calculator.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/topologies/tool_loop/` and `src/substrate/tools/calculator.py` do not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/tool_loop/`, the package of two modules and its record, removed

### Edits

`git rm -r src/substrate/examples/tool_loop`.

### Content assertions

- Run before the removal: `sh -c '! git grep -nE "substrate[.]examples[.]tool_loop|substrate[.]examples import tool_loop|substrate/examples/tool_loop|walkthrough_model_step" -- ":!process" ":!docs/specs" ":!CHANGELOG.md" ":!src/substrate/examples/tool_loop"'`
- `sh -c 'test -z "$(git ls-files src/substrate/examples/tool_loop)"'`

### Command exit codes

- `git rm -r src/substrate/examples/tool_loop` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/topologies/tool_loop/test_tool_loop_declared.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted. `walkthrough_model_step` and its two constants, which the plan names, became `--model` and `--task` of the new example in card 200.

## done criteria

The old package is gone, and nothing named it.

## notes

If the first assertion fails, stop and report the file it names (E4).

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One package of two modules and its record, one concept.
