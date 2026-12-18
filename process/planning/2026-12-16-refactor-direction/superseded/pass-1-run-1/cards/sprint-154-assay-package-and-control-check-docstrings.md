# Sprint 154 — the assay package and its control check open with one plain sentence

```yaml
---
id: 154
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. No card before this one changes `research/assay/__init__.py` or `research/assay/control_check.py`.

## scope

Replace the module docstrings of `research/assay/__init__.py` (which cites "round1", sprint 2 and "§8.4") and `research/assay/control_check.py` (which cites sprint 3, "§4.1" and "R-3") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is one line, equal to the sentence below, and the tests that import the two modules pass.

## prerequisites

- none
- Deck order: after 153.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/assay/__init__.py` (66 lines)
- `research/assay/control_check.py` (68 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the imports and `__all__` of `__init__.py` and every line of code in `control_check.py` stay. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `research/assay/__init__.py`
- `research/assay/control_check.py`

### Steps

1. In `research/assay/__init__.py`, replace lines 3–14.

   Old:

```python
"""The objective-validation ("assay") layer — benchmark a topology's OUTCOME against an external
benchmark, distinct from the runtime's intrinsic validation (conformance / replay / observation,
which prove the wiring runs, not that a topology beats a baseline).

Working name "assay" (a test of worth); the package name is provisional pending the vocabulary
session (docs/benchmarking/benchmarking-design-round1.md §8.4). Sprint 2 ships the Oracle taxonomy;
later sprints add the control-ran conformance check and the control plane (Suite / Arm / Trial /
Report).

Layering: research imports `substrate` and `substrate.models` by public name and the `research`
modules beside it; nothing in the `substrate` package imports research.
"""
```

   New:

```python
"""The assay package: suites of cases and arms, the oracles that grade them, and the report."""
```

   The file is then 55 lines; the blank line and `from research.assay.control_check import FAIL, NO_CONTROL, PASS, ControlRanCheck, check_control_ran` follow unchanged.

2. In `research/assay/control_check.py`, replace lines 3–11.

   Old:

```python
"""The control-ran conformance check — Sprint 3, the anti-cargo-cult enforcement surface.

The round-1 design (§4.1) requires a reported result to be a delta against a control that ACTUALLY
RAN — and that this be an EXECUTABLE check, not a type. The project's own scar tissue is the reason:
a type happily told a lie (the dead `LET_FINISH` enum; the fake-but-named-real R-3 'checker'), both
green under mypy, caught only by reading the claim against the code. So the guard is a function over
the collected CaseResults, three-state, and `build_report` refuses to emit any delta unless it
returns `pass`. There is no way to get a delta number without the control having run on every Case.
"""
```

   New:

```python
"""Checks that a suite's control arm ran on every case before a report gives any delta."""
```

   The file is then 60 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p research/assay/__init__.py` prints `"""The assay package: suites of cases and arms, the oracles that grade them, and the report."""`.
- `sed -n 3p research/assay/control_check.py` prints `"""Checks that a suite's control arm ran on every case before a report gives any delta."""`.
- `test "$(wc -l < research/assay/__init__.py)" -eq 55 && test "$(wc -l < research/assay/control_check.py)" -eq 60` returns 0.
- `sh -c "! grep -qiE 'sprint|round1|round-1|§|R-3' research/assay/__init__.py research/assay/control_check.py"` returns 0.
- `head -1 research/assay/__init__.py research/assay/control_check.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/assay/__init__.py research/assay/control_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/assay/__init__.py research/assay/control_check.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/assay/test_assay_control_plane.py research/tests/assay/test_assay_grader_error_and_qualifiers.py research/tests/assay/test_assay_realmodel.py research/tests/assay/test_assay_cells.py research/tests/assay/test_assay_report_arm_fields.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: both files are under `research/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `33 passed, 2 deselected`, as at `76feb96b`. The first three files import `research.assay`; `test_assay_cells.py` and `test_assay_report_arm_fields.py` import `research.assay.control_check`. The two deselected tests are the `realmodel` tests of `test_assay_realmodel.py`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 1 and 2 of the list in `DECK-chunk-1.md` (counted from `research/assay/__init__.py`, the card-137 entry left out). The sentence says what the file does when pass 1 ends (deck Settled 9); the sprint, round and section citations go, and so does the path `docs/benchmarking/benchmarking-design-round1.md`.
- The old layering paragraph of `__init__.py` ("nothing in the `substrate` package imports research") states a layering rule, not what the file does.
- `W505` holds docstrings to 100 columns; the new lines are 95 and 90 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
