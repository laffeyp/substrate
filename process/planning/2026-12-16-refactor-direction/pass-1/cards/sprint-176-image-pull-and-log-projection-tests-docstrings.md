# Sprint 176 — the image-pull and log-projection tests open with one plain sentence

```yaml
---
id: 176
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes either file.

## scope

Replace the module docstrings of `research/tests/swebench/test_image_pull_events.py` (which cites sprints 190 and 192 and a § mark) and `research/tests/swebench/test_log_projection_oracle_producer_failed.py` (which cites sprint 200a) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their nine tests.

## prerequisites

- none (deck order: after 175)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/test_image_pull_events.py` (44 lines)
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py` (161 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the assertion message on line 35 of `test_image_pull_events.py` ("Sprint 192 wired all three") is a string in a test body and stays. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/test_image_pull_events.py`
- `research/tests/swebench/test_log_projection_oracle_producer_failed.py`

### Steps

1. In `research/tests/swebench/test_image_pull_events.py`, replace lines 3–16.

   Old:

```python
"""Sprint 192 (roadmap v2 S5.4): typed events on the B4 Docker image-pull boundary.

The runner's `_pull` helper emits canonical JSON events to stderr per vocab v0.3 § G.3:
`ImageRequested`, `ImagePulled`, `ImageMissing`. Same shape as Sprint 190's `_mother_clone`
events; prep runs before any substrate topology, so stderr is the honest emit surface.

Testing the runner's `_pull` requires the confirmatory-runner's `_run` async coroutine to
kick off; rather than construct that setup, this test uses the same emit shape at a
smaller scope — the JSON line structure the confirmatory runner writes matches the same
`{t, kind, boundary, payload}` shape as `_emit_repo_clone_event` at `swebench_suite.py`.
Substance test: verify the runner's source contains the three tag names and the
`boundary=image_pull` marker so a future refactor that renames or drops any of the three
events fails this pin.
"""
```

   New:

```python
"""Tests that the confirmatory runner emits its three image-pull events."""
```

   The file is then 31 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `research/tests/swebench/test_log_projection_oracle_producer_failed.py`, replace lines 3–23.

   Old:

```python
"""Sprint 200a (roadmap v2 S9 close): `SwebenchLogProjectionOracle` distinguishes
essential-producer failure from Draft-Exhausted at the row level.

The S9 wire-check surfaced two `tool_loop_container` cells whose `solve` producer died
of `docker rc=125` on Apple Silicon. The pre-Sprint-200a oracle returned
`Verdict.FAIL, reason=""` for both — indistinguishable from an honest "arm produced no
patch to grade" outcome. The report reads the row, so mechanism failures counted as arm
failures. Sprint 200a scans for `substrate.ProducerFailed` on `solve`/`grader` and
surfaces `Verdict.NO_VERDICT` with the reason classified via `classify_reason_string`.

Tests pin the row-level distinction:
- ProducerFailed on `solve` with docker error → NO_VERDICT, reason=docker_error.
- ProducerFailed on `grader` with git error → NO_VERDICT, reason=git_error.
- ProducerFailed on a non-essential producer (`localize` say) → NOT the trigger; the
  no-grade fallback still fires FAIL. Only `solve` and `grader` count.
- No ProducerFailed AND no GradeResult → FAIL with the no-grade detail (backward compat).
- GradeResult present takes precedence over any ProducerFailed on the record (a grader
  that fired after a slot-N solve failed still counts).
- The runner's `_classify_cell_error` routes through the same `classify_reason_string`
  helper — one source of truth.
"""
```

   New:

```python
"""Tests how the log-projection oracle grades records that hold a failed producer."""
```

   The file is then 141 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/tests/swebench/test_image_pull_events.py` prints `"""Tests that the confirmatory runner emits its three image-pull events."""`.
- `sed -n 3p research/tests/swebench/test_log_projection_oracle_producer_failed.py` prints `"""Tests how the log-projection oracle grades records that hold a failed producer."""`.
- `test "$(wc -l < research/tests/swebench/test_image_pull_events.py)" -eq 31 && test "$(wc -l < research/tests/swebench/test_log_projection_oracle_producer_failed.py)" -eq 141` returns 0.
- `sh -c "! grep -qE '§' research/tests/swebench/test_image_pull_events.py"` returns 0.
- `sh -c "! grep -qiE 'sprint' research/tests/swebench/test_log_projection_oracle_producer_failed.py"` returns 0.
- `head -1 research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_log_projection_oracle_producer_failed.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `9 passed` (2 and 7), as at `76feb96b`. No Docker, network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 45 and 46 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The "Sprint 192" string in an assertion message of `test_image_pull_events.py` is not the module docstring; this card leaves it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
