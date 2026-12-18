---
id: 104
status: pending
phase: 2
pass_kind: architecture
---

# Sprint 104 — run_manifest.py goes

## scope

`runtime/run_manifest.py` is deleted, with its line in the target tree. `docs/api.md` names `describe` where it names the Topology's other methods.

## prerequisites

- 103 (takes the last call away)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-2/FORM.md`, "Files", §5 and gate 1
- `src/substrate/runtime/run_manifest.py`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the target tree
- `docs/api.md`, lines 22–41
- `tests/topology/test_describe.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- The headings of `docs/api.md` still name exactly `substrate.__all__`.

## artifact contract

### Files created

- none

### Files deleted

- `src/substrate/runtime/run_manifest.py`, with `git rm src/substrate/runtime/run_manifest.py`

### Files modified

- `docs/api.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, one line of the tree

### Edits

**`docs/api.md`**, in the entry `Topology`, line 29. Old:

```
`to_registration()` lowers it to the structure the runtime drives, and `as_fragment()` returns the arrangement without its initials and termination, for composing.
```

New:

```
`to_registration()` lowers it to the structure the runtime drives, `describe(registration)` gives the `TopologyManifest` that the run records in `RunStarted`, and `as_fragment()` returns the arrangement without its initials and termination, for composing.
```

**`process/planning/2026-12-16-refactor-direction/FORM-substrate.md`**, in the target tree. Old:

```
    run_finalisation.py
    run_manifest.py
    run_result.py
```

New:

```
    run_finalisation.py
    run_result.py
```

### Content assertions

- `test ! -e src/substrate/runtime/run_manifest.py`
- `sh -c '! git grep -nP "\brun_manifest\b" -- src tests research scripts docs pyproject.toml'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 mypy src/substrate` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py tests/test_public_api.py tests/topology/test_describe.py tests/record/test_topology_manifest.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 11: code nobody uses is deleted.

## done criteria

Gate 1 of the form holds for `run_manifest`.

## notes

What the module built is tested through the form that remains: the description in `tests/topology/test_describe.py`, the whole `RunStarted` in the frames that `tests/runtime/test_failure_frames.py` and `scripts/diff_regenerated_records.py` compare. The test name `test_fresh_run_manifest_initial_producers_equal_topology_initial` holds the words without naming the module; `\b` keeps it out of the search.

The sentence in `docs/api.md` is there because `describe` is a public method and `Registrable` asks for it. `process/WORKING_AGREEMENT.md` names the module twice; card 108 changes those rows.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files and the one tree line, one concept.
