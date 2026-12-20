---
id: 1111
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1111 — a bundle ships no empty file

*Committed in substrate-ui.*

## scope

The shipped bundle `harness` holds its `bundle.toml` and its `methodology.md`. Its `per-turn.md` and `style.md`, which are empty, go. The bundle reads as it did.

## prerequisites

- 510 (leaves the loader), 608 (takes the empty file out of the bundle `pair_coding`)
- 951 (the tests of the bundles stand in their folder)

## context_files

- `../standards/python-form.md`, "The structure test"
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/FORM-substrate-ui.md`, "What goes"
- `topologies/session/prompt_assembly/guidance_bundles/bundles.py`, `_read_prose_slot`
- `topologies/session/prompt_assembly/guidance_bundles/shipped/harness/`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `load_bundle("harness")` gives the same value, and `GET /api/bundles` the same row: an empty slot is not counted today either.
- `bundle create` without `--wizard` still writes empty slot files into the user's folder, for the user to fill.

## artifact contract

### Files created

- none

### Files modified

- removed: `topologies/session/prompt_assembly/guidance_bundles/shipped/harness/per-turn.md` and `style.md`

### Edits

Run from the root of the repository, in this order. The first command keeps what the bundle reads today:

```
uv run --project . python -c 'from topologies.session.prompt_assembly.guidance_bundles.bundles import bundles_index, load_bundle; print(load_bundle("harness"), bundles_index())' > "${TMPDIR:-/tmp}/harness-bundle.before"
git rm -q topologies/session/prompt_assembly/guidance_bundles/shipped/harness/per-turn.md topologies/session/prompt_assembly/guidance_bundles/shipped/harness/style.md
```

### Content assertions

- The bundle and the list of bundles read as before:

```
bash -c 'uv run --project . python -c "from topologies.session.prompt_assembly.guidance_bundles.bundles import bundles_index, load_bundle; print(load_bundle(\"harness\"), bundles_index())" | diff "${TMPDIR:-/tmp}/harness-bundle.before" -'
```

- No file of the app's Python packages is empty: `sh -c 'test -z "$(git ls-files -z backend command_line topologies | xargs -0 -I{} find {} -size 0)"'`

### Command exit codes

- `uv run --project . python -m pytest tests/topologies/session/prompt_assembly/guidance_bundles tests/topologies/session/prompt_assembly/test_prompt_fragment_bundle.py tests/backend/runs/test_server_records_bundles.py tests/command_line/test_bundle_verbs.py -q -p no:cacheprovider` returns 0

## observation contract

The tests of the bundles load each shipped bundle, and `test_server_records_bundles.py` asks a served backend for the list.

## rules

- Direction 6: no file of the repository is empty.

## done criteria

No file under `backend/`, `command_line/` or `topologies/` is empty.

## notes

`_read_prose_slot` gives an empty text for a slot that has neither a file nor a folder. A copy of the bundle without the two files was loaded beside the bundle of today on 2026-12-20, and the two were equal.

The form lists the two files under "What goes". No card before this one takes them out.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files removed, one concept.
