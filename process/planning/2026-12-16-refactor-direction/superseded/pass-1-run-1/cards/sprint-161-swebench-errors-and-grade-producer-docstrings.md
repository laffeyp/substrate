# Sprint 161 — the SWE-bench errors and grade producer modules open with one plain sentence

```yaml
---
id: 161
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/swebench/errors.py` or `research/swebench/grade_producer.py`.

## scope

Replace the module docstrings of `research/swebench/errors.py` (which names `src/substrate/errors.py`, a file that does not exist, and `assay/swebench.py`, also absent) and `research/swebench/grade_producer.py` (which cites sprints 193, 195 and 196 and "WORKING_AGREEMENT §") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 160.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/errors.py` (63 lines)
- `research/swebench/grade_producer.py` (118 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no line of code or `__all__` changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/errors.py`
- `research/swebench/grade_producer.py`

### Steps

1. In `research/swebench/errors.py`, replace lines 3–15. The docstring closes on line 15 itself, after `whole boundary (H-3 ratified 2026-08-10).`

   Old:

```python
"""Typed exception hierarchy for the SWE-bench runner (F4, holistic review 2026-08-10).

Substrate ships its own exception hierarchy at `src/substrate/errors.py` for record + runtime
errors (`SubstrateError`, `BusLockedError`, `ProducerNotFound`, etc.); SWE-bench needs a
separate set for the boundary between the assay and the outside world (Docker, git, the
official harness). String-matching `repr(exc)` for `"docker"` / `"container"` / `"git"` is the
exact drift pattern Substrate's own typed hierarchy exists to eliminate.

Every exception here IS-A `SwebenchRunnerError`, itself a `RuntimeError` so an existing
broad handler keeps working. New code catches by type. `reason` is the shared closed-set
string from `_HARNESS_REASONS` at `assay/swebench.py`, so the runner's typed row and the
oracle's `Verdict.NO_VERDICT` reason field carry the SAME wire form — one lexicon across the
whole boundary (H-3 ratified 2026-08-10)."""
```

   New:

```python
"""The exceptions the SWE-bench runner raises at Docker, git and harness boundaries."""
```

   The file is then 51 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/swebench/grade_producer.py`, replace lines 3–17.

   Old:

```python
"""Grade producer factory — Sprint 195 (roadmap v2 S6, part 1 of 2).

A substrate producer that wraps `assay/swebench.py::run_swebench_one` and emits a single
`GradeResult` event onto the run's bus after the harness call terminates. Consumers wire
this producer via a trigger on `SelectedPatch` so the topology's own record carries the
grade rather than an external oracle running Docker after the fact.

`run_swebench_one` is a blocking subprocess call (Sprint 193 already emits typed harness
events to stderr for the boundary). The producer runs the blocking call via
`asyncio.to_thread` so the topology's event loop stays live during grade wall-clock.

Consumer sprint (Sprint 196) wires this producer into `swebench_solve_and_grade_topology`
and adds `SwebenchLogProjectionOracle` reading `GradeResult`. This sprint lands the
primitive; Sprint 196 lands the live consumer per WORKING_AGREEMENT § Primitive-plus-consumer.
"""
```

   New:

```python
"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""
```

   The file is then 104 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/swebench/errors.py` prints `"""The exceptions the SWE-bench runner raises at Docker, git and harness boundaries."""`.
- `sed -n 3p research/swebench/grade_producer.py` prints `"""A Producer and Trigger that grade a SelectedPatch with the SWE-bench harness."""`.
- `test "$(wc -l < research/swebench/errors.py)" -eq 51 && test "$(wc -l < research/swebench/grade_producer.py)" -eq 104` returns 0.
- `sh -c "! grep -qiE 'sprint|§|src/substrate/errors|assay/swebench' research/swebench/errors.py research/swebench/grade_producer.py"` returns 0.
- `head -1 research/swebench/errors.py research/swebench/grade_producer.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/errors.py research/swebench/grade_producer.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/errors.py research/swebench/grade_producer.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_log_projection_oracle_producer_failed.py research/tests/swebench/test_grade_producer.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `14 passed`, as at `76feb96b`. No test imports `research.swebench.errors` directly; `research/swebench/confirmatory.py:24` imports `SwebenchRunnerError` from it, and the first two test files import `research.swebench.confirmatory`. `test_grade_producer.py` imports `research.swebench.grade_producer`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 15 and 16 of the list in `DECK-chunk-1.md`. The sentence says what the file does when pass 1 ends (deck Settled 9); the review, sprint and working-agreement citations go, and so do the two dead paths.
- Each exception's `reason` stays set in its class body from `substrate.evaluation.assay_format`; `grade_piece` and `grade_producer_factory` stay as they are.
- `W505` holds docstrings to 100 columns; the new lines are 87 and 83 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
