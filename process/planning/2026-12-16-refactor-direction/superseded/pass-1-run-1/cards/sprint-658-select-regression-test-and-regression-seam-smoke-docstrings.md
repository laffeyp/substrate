# Sprint 658 — `test_swebench_select_regression.py` and `regression_seam_smoke.py` open with one plain sentence

```yaml
---
id: 658
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file (`DECK-chunk-2-remaining.md`, search S4).

## scope

Replace the module docstrings of `research/tests/swebench/solver/test_swebench_select_regression.py` (lines 3–6, which cite "review #65") and `scripts/_deprecated/regression_seam_smoke.py` (lines 3–13, which cite "review #69") with one plain sentence each, saying what the file tests or does. The property to check: each file's module docstring is the one line below, the test passes and the script compiles.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/tests/swebench/solver/test_swebench_select_regression.py` (121 lines)
- `scripts/_deprecated/regression_seam_smoke.py` (128 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change. The `#` comments inside `main()` of the script (lines 49, 55–56, 76–77, 81, 83–84, 100–103, 113, 122–123 at `fbddbee4`) are not this card's concern and stay.

## artifact contract

### Files created

- none

### Files modified

- `research/tests/swebench/solver/test_swebench_select_regression.py`
- `scripts/_deprecated/regression_seam_smoke.py`

### Steps

1. In `research/tests/swebench/solver/test_swebench_select_regression.py`, replace lines 3–6.

   Old:

```python
"""The deterministic proximity test-picker (finding 17b / review #65). Pure checkout-vs-patch logic
— the observable is the chosen regression file set. Includes the real flask-4045 shape: the fix
touches src/flask/blueprints.py, so test_blueprints.py is change-related and must be EXCLUDED (stem
match), while an unrelated test like test_json.py stays IN the regression set."""
```

   New:

```python
"""Tests the regression test picker: touched files, related tests, exclusions and the command."""
```

   Line 4 stays blank and line 5 is then `from research.swebench.solver.select_regression import (`. The file is then 118 lines.

2. In `scripts/_deprecated/regression_seam_smoke.py`, replace lines 3–13.

   Old:

```python
"""NET #2 (review #69): smoke the REAL regression SEAM end to end on the live flask-4045 image — the
seam the gold-fed solve sidestepped with _PassRunner. This drives the ACTUAL firewall-clean
regression command (proximity picker -> build_regression_command, reusing swebench's own install +
test_cmd) through the real DockerTestRunner, with the gold patch applied, and confirms the picked
UNRELATED tests pass (regression holds) — proving the command + container before the signal is ever
trusted to drive selection.

Also runs the per-instance firewall assertion and prints exclude_delta (the harness-assist
disclosure). Real, slow, env-gated (Docker + the cached image). Run on the Architect's box, never in
CI.
"""
```

   New:

```python
"""Runs the regression test command on the live flask-4045 image with the gold patch applied."""
```

   Line 4 stays blank and line 5 is then `import subprocess`. The file is then 118 lines.

### Content assertions

- `sed -n 3p research/tests/swebench/solver/test_swebench_select_regression.py` prints `"""Tests the regression test picker: touched files, related tests, exclusions and the command."""`.
- `sed -n 3p scripts/_deprecated/regression_seam_smoke.py` prints `"""Runs the regression test command on the live flask-4045 image with the gold patch applied."""`.
- `test "$(wc -l < research/tests/swebench/solver/test_swebench_select_regression.py | tr -d ' ')" = 118 && test "$(wc -l < scripts/_deprecated/regression_seam_smoke.py | tr -d ' ')" = 118` returns 0.
- `sh -c "! grep -q 'review #' research/tests/swebench/solver/test_swebench_select_regression.py scripts/_deprecated/regression_seam_smoke.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/tests/swebench/solver/test_swebench_select_regression.py scripts/_deprecated/regression_seam_smoke.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/tests/swebench/solver/test_swebench_select_regression.py scripts/_deprecated/regression_seam_smoke.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/_deprecated/regression_seam_smoke.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_swebench_select_regression.py -q`

No `mypy` command: neither file is under `src/substrate`. The script needs Docker and the flask-4045 image and is not run; `py_compile` checks that it still parses.

## observation contract

- The pytest command passes as at `fbddbee4` (twelve tests).
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-58 and G4-59; Settled G3. Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
