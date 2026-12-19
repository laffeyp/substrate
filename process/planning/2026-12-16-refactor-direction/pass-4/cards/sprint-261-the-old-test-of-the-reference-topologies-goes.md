---
id: 261
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 261 — the old test of the reference topologies goes

## scope

`tests/examples/spec_references/test_reference_topologies.py` is removed. Each behavior it checks is checked in the tests of the new examples.

## prerequisites

- 225, 231, 238 (create the tests that take its place)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/examples/spec_references/test_reference_topologies.py`
- `tests/examples/ensemble/test_ensemble.py`, `tests/examples/pipeline/test_pipeline.py` and `tests/examples/code_synthesis/test_code_synthesis.py`, as cards 225, 231 and 238 create them

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `src/substrate/examples/spec_references/` does not change; the closing group removes it.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/spec_references/test_reference_topologies.py`, removed with `git rm`

### Edits

What each old test checks, and where it is checked now:

| Old | New |
| --- | --- |
| `test_r1_ensemble_adjudicates_after_quorum` | `test_the_adjudicator_starts_once_when_a_quorum_has_answered`, `test_the_verdict_is_the_answer_of_one_member`, `test_the_record_replays_its_decisions` |
| `test_r1_cancels_lingering_losers_on_adjudication` | `test_the_members_still_at_work_are_cancelled_after_the_verdict` |
| `test_r2_error_cascade_pauses_then_resumes` | the seven tests of `test_pipeline.py` that run with the faulty rows |
| `test_r3_composed_exports_only_artifact_ready` | `test_only_the_artifact_leaves_the_inner_run`, `test_the_inner_run_has_a_whole_record_of_its_own`, `test_a_declaration_split_between_chunks_is_announced_whole_and_once` |

### Content assertions

- `sh -c '! test -e tests/examples/spec_references/test_reference_topologies.py'`

### Command exit codes

- `git rm tests/examples/spec_references/test_reference_topologies.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/ensemble tests/examples/pipeline tests/examples/code_synthesis -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: the tests of an example are in the folder of its name.

## done criteria

The old file is gone and the three new ones pass.

## notes

C12: the test names the path of a package whose new forms are elsewhere, and `CHUNKS.md` says the card group that writes the new tests removes the old. Until the closing group removes the old modules, `tests/examples/test_real_model_demos.py` still imports them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
