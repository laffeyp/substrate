# Sprint 175 — the grade-producer and harness-event tests open with one plain sentence

```yaml
---
id: 175
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_grade_producer.py` (which cites sprints 195 and 196) and `research/tests/swebench/test_harness_events.py` (which cites sprints 190, 192 and 193 and names `assay/swebench.py` and `tests/test_assay_swebench_harness_binding.py`, paths that do not exist) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their five tests.

## prerequisites

- none (deck order: after 174)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_grade_producer.py` (86 lines)
- `research/tests/swebench/test_harness_events.py` (77 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the assertion message on line 75 of `test_harness_events.py` ("Sprint 193 wired all five") is a string in a test body and stays. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_grade_producer.py`
- `research/tests/swebench/test_harness_events.py`

### Steps

1. In `research/tests/swebench/test_grade_producer.py`, replace lines 3–10.

   Old:

```python
"""Sprint 195 (roadmap v2 S6 part 1 of 2): `grade_producer_factory` wraps
`run_swebench_one` as a Substrate producer emitting `GradeResult` on the record.

The empty-patch fast path exits `run_swebench_one` with `Verdict.FAIL` before any
subprocess spawns — deterministic under any environment. This test verifies the producer
yields a single `GradeResult` with the mapped wire strings when given an empty patch;
Sprint 196's consumer sprint verifies the wire-into-a-topology shape.
"""
```

   New:

```python
"""Tests the grade producer that turns a harness outcome into one GradeResult."""
```

   The file is then 79 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/test_harness_events.py`, replace lines 3–16.

   Old:

```python
"""Sprint 193 (roadmap v2 S5.6): typed events on the B6 swebench-harness boundary.

`run_swebench_one` at `assay/swebench.py:397` emits `HarnessCallFired` on entry, then one
of `HarnessReportRead` / `HarnessCompleted` / `HarnessTimeout` / `HarnessError` on the
terminal branch. Same stderr-JSON pattern as Sprint 190's repo-clone events and Sprint 192's
image-pull events.

The empty-patch fast path exits before spawning the harness subprocess and is deterministic
under any environment (no Docker, no swebench install needed) — cover it here. The four
Docker-dependent branches (Timeout / ContainerCrashed / MissingReport / Completed via
`read_resolved`) fire under live Docker and land under
`tests/test_assay_swebench_harness_binding.py` when the swebench harness gate is enabled.
Source-scan pins verify the emit call sites survive future edits.
"""
```

   New:

```python
"""Tests the events the SWE-bench harness boundary writes to stderr."""
```

   The file is then 64 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_grade_producer.py` prints `"""Tests the grade producer that turns a harness outcome into one GradeResult."""`.
- `sed -n 3p research/tests/swebench/test_harness_events.py` prints `"""Tests the events the SWE-bench harness boundary writes to stderr."""`.
- `test "$(wc -l < research/tests/swebench/test_grade_producer.py)" -eq 79 && test "$(wc -l < research/tests/swebench/test_harness_events.py)" -eq 64` returns 0.
- `sh -c "! grep -qiE 'sprint' research/tests/swebench/test_grade_producer.py"` returns 0.
- `sh -c "! grep -qE 'assay/swebench.py|tests/test_assay_swebench_harness_binding' research/tests/swebench/test_harness_events.py"` returns 0.
- `head -1 research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_grade_producer.py research/tests/swebench/test_harness_events.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `5 passed` (3 and 2), as at `76feb96b`. No Docker is used: the empty-patch path returns before the harness subprocess.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 43 and 44 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The "Sprint 193" string in the assertion message of `test_harness_source_contains_five_event_kinds` is not the module docstring and is outside the gap-B concern; this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
