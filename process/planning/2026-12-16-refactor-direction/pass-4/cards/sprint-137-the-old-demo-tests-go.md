---
id: 137
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 137 — the old tests of three examples go

## scope

`tests/examples/conversation/test_conversation_demos.py` is removed. Its five tests check the debate, the prisoner's dilemma and the two analysts in their old form, and each has its new form in the example's own folder.

## prerequisites

- 121, 128, 135 (create the tests that replace it)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/pass-4/CHUNKS.md`, "A test moves with its example"
- `tests/examples/conversation/test_conversation_demos.py`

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

- `tests/examples/conversation/test_conversation_demos.py`, removed

### Edits

**`tests/examples/conversation/test_conversation_demos.py`**: `git rm` the file.

| Old test | Checked now in |
| --- | --- |
| `test_debate_runs_round_robin` | `debate/test_topology.py`, `test_the_sides_alternate_for_three_rounds` |
| `test_prisoners_dilemma_one_shot` | `prisoners_dilemma/test_topology.py`, `test_each_prisoner_speaks_once` |
| `test_prisoners_dilemma_decision_is_on_the_record` | `prisoners_dilemma/test_topology.py`, `test_each_decision_is_recorded_by_the_prisoner_who_made_it` |
| `test_intel_asymmetry_runs_and_is_deterministic` | `intel_asymmetry/test_topology.py`, `test_each_turn_ends_with_the_call_of_its_analyst` and `test_the_same_stand_ins_give_the_same_record` |
| `test_intel_asymmetry_jointcall_is_on_the_record` | `intel_asymmetry/test_topology.py`, `test_each_turn_ends_with_the_call_of_its_analyst` and `test_a_call_is_read_from_an_answer` |

### Content assertions

- `sh -c '! test -e tests/examples/conversation/test_conversation_demos.py'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 pytest tests/examples/debate/test_topology.py tests/examples/prisoners_dilemma/test_topology.py tests/examples/intel_asymmetry/test_topology.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: a test is in the folder of the example it tests.

## done criteria

The file is gone, and the three files that replace it pass.

## notes

`CHUNKS.md` orders the removal (C12). It is a card of its own because the file holds the tests of three examples.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One file, one concept.
