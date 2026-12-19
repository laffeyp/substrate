---
id: 328
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 328 — the old test of the CI configurations goes

## scope

`tests/examples/test_examples_are_declarations.py` is removed. It checks that the ten configurations of the old examples and that of `code_review` build a Topology; other tests now run each of them.

## prerequisites

- 325 (runs the CI configuration of every example)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_examples_are_declarations.py`
- `tests/topologies/code_review/test_code_review_golden_master.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the file checked is checked by another test.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_examples_are_declarations.py`, removed

### Edits

**`tests/examples/test_examples_are_declarations.py`**: `git rm` the file.

| What it checked | Checked now in |
| --- | --- |
| each old configuration builds a Topology | `test_committed_records.py`, which runs the configurations of every example |
| the configuration of `code_review` builds a Topology | `test_code_review_golden_master.py`, which runs it |
| there are eleven | each example that can be run has a record, `test_an_example_has_a_committed_record` |

### Content assertions

- `sh -c '! test -e tests/examples/test_examples_are_declarations.py'`

### Command exit codes

- `git rm tests/examples/test_examples_are_declarations.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/topologies/code_review/test_code_review_golden_master.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 21: a run of a configuration checks more than its type does.

## done criteria

The file is gone.

## notes

C12: the test names `substrate.examples.ci_configurations`, which card 347 removes.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
