# Sprint 167 — the salvage-runner and container-event tests open with one plain sentence

```yaml
---
id: 167
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 107 changes line 41 of `research/tests/assay/test_run_suite_with_salvage.py` and leaves its docstring as quoted below; no card before this one changes `research/tests/swebench/solver/test_container_events.py`.

## scope

Replace the module docstrings of `research/tests/assay/test_run_suite_with_salvage.py` (which cites sprints 199 and 199b) and `research/tests/swebench/solver/test_container_events.py` (which cites sprints 190 and 194) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 13 tests.

## prerequisites

- 107 (changes line 41 of `test_run_suite_with_salvage.py`, `from substrate.producer.definition import Producer` to `from substrate.producer import Producer`; the file stays 418 lines and lines 3–20 are as quoted in step 1)
- Deck order: after 166.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/assay/test_run_suite_with_salvage.py` (418 lines after 107)
- `research/tests/swebench/solver/test_container_events.py` (113 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/assay/test_run_suite_with_salvage.py`
- `research/tests/swebench/solver/test_container_events.py`

### Steps

1. In `research/tests/assay/test_run_suite_with_salvage.py`, replace lines 3–20.

   Old:

```python
"""Sprint 199 (roadmap v2 S7a): the generic per-cell orchestrator `run_suite_with_salvage`.

The confirmatory SWE-bench runner has grown to 1045 lines because every generic piece — cell
concurrency, salvage short-circuit, per-cell wall-clock, typed exception classification,
row-write serialization — was written inline. Sprint 199 lifts that into `assay/run.py` so
Sprint 199b (roadmap v2 S7b) can rewrite the runner around it in ~350 lines.

Tests pin the extracted contract:
- Every triple runs; outcomes carry (arm, case, trial, source, root, ...).
- A cell whose record already sits under `salvage_dir` regrades WITHOUT calling the topology
  (source="salvage", usage=_ZERO, elapsed=0).
- A cell that raises past the classifier's halt gate stops the sweep with the original traceback.
- A cell that raises with halt=False becomes an ERROR outcome and the sweep continues.
- Per-cell `PerCellBudget.time_s` trips `asyncio.wait_for` — the timeout raises TimeoutError
  the classifier maps to (`timed_out`, halt=False), so the sweep continues past the flake.
- `on_outcome` fires exactly once per completed cell (RUN + SALVAGE + ERROR).
- `skip(arm, case, trial)` bypasses a triple entirely; skipped triples are not in the returned list.
"""
```

   New:

```python
"""Tests run_suite_with_salvage: salvage, error classes, budgets, hook, skip and concurrency."""
```

   The file is then 401 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/solver/test_container_events.py`, replace lines 3–12.

   Old:

```python
"""Sprint 194 (roadmap v2 S5.3): typed events on the B3 Docker container-lifecycle boundary.

`DockerTestRunner.run` emits `ContainerRequested` on entry, then one of `ContainerExited`
(normal termination — carries `exit_code`) or `ContainerKilled` (timeout / start-failure)
on the terminal branch. Same stderr-JSON pattern as Sprint 190's repo-clone events.

Substance tests without live Docker: monkeypatch `subprocess.run` to simulate the timeout
+ OSError + normal-exit paths. Source-scan pin catches the three event kinds surviving a
future edit.
"""
```

   New:

```python
"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""
```

   The file is then 104 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/assay/test_run_suite_with_salvage.py` prints `"""Tests run_suite_with_salvage: salvage, error classes, budgets, hook, skip and concurrency."""`.
- `sed -n 3p research/tests/swebench/solver/test_container_events.py` prints `"""Tests the container events DockerTestRunner writes on exit, timeout and start failure."""`.
- `test "$(wc -l < research/tests/assay/test_run_suite_with_salvage.py)" -eq 401 && test "$(wc -l < research/tests/swebench/solver/test_container_events.py)" -eq 104` returns 0.
- `sh -c "! grep -qiE 'sprint|roadmap' research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/solver/test_container_events.py"` returns 0.
- `grep -cE '^(async )?def test_' research/tests/assay/test_run_suite_with_salvage.py` prints `9`; the same for `research/tests/swebench/solver/test_container_events.py` prints `4`.
- `head -1 research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/solver/test_container_events.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/solver/test_container_events.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/solver/test_container_events.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_run_suite_with_salvage.py research/tests/swebench/solver/test_container_events.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `13 passed` (9 and 4), as at `76feb96b`. `test_container_events.py` replaces `subprocess.run` with a stand-in, so no Docker runs.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 27 and 28 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9); the sprint and roadmap citations and the list of pinned behaviors go. Each listed behavior has its own named test function in the file.
- `W505` holds docstrings to 100 columns; the new lines are 96 and 92 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
