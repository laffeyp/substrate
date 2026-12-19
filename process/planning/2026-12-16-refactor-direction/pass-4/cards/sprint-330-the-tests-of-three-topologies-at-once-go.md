---
id: 330
status: pending
phase: 4
pass_kind: architecture
---

# Sprint 330 — the two files that test three topologies at once go

## scope

`tests/examples/test_topology_pressure.py` and `tests/examples/test_topology_replay.py` are removed. Both test `code_review`, `pair_coding` and `recursive_decomposition` together, and each behavior has its place in the folder of its topology.

## prerequisites

- 175, 182 (test pair coding and recursive decomposition)
- 327 (reads the committed records with the command line)
- 329 (tests the code review)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `tests/examples/test_topology_pressure.py`
- `tests/examples/test_topology_replay.py`
- `process/planning/2026-12-16-refactor-direction/pass-4/DECK-loops.md`, "Cross-package"

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every behavior the two files checked is checked by another test.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_topology_pressure.py`, removed
- `tests/examples/test_topology_replay.py`, removed

### Edits

`git rm` the two files.

| Old test | Checked now in |
| --- | --- |
| `test_cli_replay_committed_record_level_2` | `test_examples_as_commands.py`, card 327; for `code_review`, `test_code_review_quorum.py`, card 329 |
| `test_cli_inspect_and_tail_committed_record` | the same two |
| `test_ci_configurations_are_log_equivalent` | `test_two_runs_write_the_same_events` of `pair_coding` and `recursive_decomposition`; `test_two_reviews_write_the_same_events` |
| `test_code_review_finalises_under_reviewer_failures` | `test_a_review_that_misses_its_quorum_ends_without_a_verdict` |
| `test_code_review_survives_a_failing_reviewer` | `test_one_failed_reviewer_does_not_stop_the_verdict` |
| `test_code_review_boundary_quorums` | `test_the_verdict_rests_on_at_least_a_quorum_of_critiques` |
| `test_pair_coding_single_chunk`, `test_pair_coding_many_chunks` | `pair_coding/test_topology.py`, `test_the_driver_writes_the_chunks_it_is_asked_for_in_order` |
| `test_recursive_depth_one_is_all_leaves`, `test_recursive_high_fanout_stress` | `recursive_decomposition/test_topology.py`, `test_every_subtask_of_the_last_depth_is_solved` |
| `test_recursive_runaway_at_shallowest_depth_is_bounded` | `recursive_decomposition/test_topology.py`, `test_a_recursion_past_its_budget_is_stopped_and_recorded` |
| `test_ci_record_replays_level_2` | `test_examples_as_commands.py`; `test_the_decisions_of_a_review_replay`; Level 3b in `tests/record/test_replay.py` |

### Content assertions

- `sh -c '! ls tests/examples/test_topology_*.py 2>/dev/null'`

### Command exit codes

- `git rm tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/pair_coding/test_topology.py tests/examples/recursive_decomposition/test_topology.py tests/record/test_replay.py` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 10: a test is in the folder of what it tests.

## done criteria

The two files are gone, and the tests that replace them pass.

## notes

C12: both files name modules that cards 347, 349 and 350 remove.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
