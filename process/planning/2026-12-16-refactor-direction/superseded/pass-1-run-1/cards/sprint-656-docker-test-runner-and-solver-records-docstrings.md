# Sprint 656 — `research/swebench/solver/docker_test_runner.py` and `records.py` open with one plain sentence

```yaml
---
id: 656
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No written card before this one changes either file (`DECK-chunk-2-remaining.md`, search S4).

## scope

Replace the module docstrings of `research/swebench/solver/docker_test_runner.py` (lines 3–15, which cite "review #67") and `research/swebench/solver/records.py` (lines 3–13, which cite "review #57 / #58") with one plain sentence each, saying what the file does. The property to check: each file's module docstring is the one line below, and the tests that import the two files pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `research/swebench/solver/docker_test_runner.py` (182 lines)
- `research/swebench/solver/records.py` (109 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no code changes.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/docker_test_runner.py`
- `research/swebench/solver/records.py`

### Steps

1. In `research/swebench/solver/docker_test_runner.py`, replace lines 3–15.

   Old:

```python
"""DockerTestRunner — run an instance's tests in its container with a candidate patch applied.

Env-gated (needs Docker + the per-instance swebench eval image). On
arm64 it runs under emulation (`--platform linux/amd64`) — the path the gold smoke proved works. The
repo lives at /testbed in the image (checked out at base_commit), so a model_patch (a git diff from
base_commit) applies cleanly.

`build_regression_command` keeps the firewall: it reuses ONLY the repo's env-setup (`pip install -e
.`) and test-runner invocation (e.g. `pytest -rA`) from swebench's per-repo spec — NEVER the
eval_script's test selection (which applies `test_patch` and names the held-out
FAIL_TO_PASS/PASS_TO_PASS tests — that script IS the grade, review #67). The test FILES come from
the checkout via the proximity picker, never the PASS_TO_PASS field.
"""
```

   New:

```python
"""Runs an instance's tests in its SWE-bench container with a candidate patch applied."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 170 lines.

2. In `research/swebench/solver/records.py`, replace lines 3–13.

   Old:

```python
"""swebench_solver records — the locked vocabulary, as frozen Structs.

Vocabulary doc: `process/signals/swebench-solver-vocabulary.md`. Registered in WORKING_AGREEMENT.

The shared best-of-N + correction records (`Draft`, `Candidate`, `Verdict`, `Solved`, `Exhausted`)
are REUSED from coding_flow as the canonical 3-consumer contract (review #57 / #58 — verified
byte-for-byte; NOT re-rolled). This module re-exports them and adds the swebench-specific LOCALIZE /
REPAIR-bridge / SELECT records that wrap the shared loop. Collections are `tuple[...]` (a frozen
record's fields are immutable — the locked vocab's `list[str]` is realized as `tuple[str, ...]` for
hash/encode stability).
"""
```

   New:

```python
"""The SWE-bench solver's record types, with the shared best-of-N records re-exported."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 99 lines.

### Content assertions

- `sed -n 3p research/swebench/solver/docker_test_runner.py` prints `"""Runs an instance's tests in its SWE-bench container with a candidate patch applied."""`.
- `sed -n 3p research/swebench/solver/records.py` prints `"""The SWE-bench solver's record types, with the shared best-of-N records re-exported."""`.
- `test "$(wc -l < research/swebench/solver/docker_test_runner.py | tr -d ' ')" = 170 && test "$(wc -l < research/swebench/solver/records.py | tr -d ' ')" = 99` returns 0.
- `sh -c "! grep -q 'review #' research/swebench/solver/docker_test_runner.py research/swebench/solver/records.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/docker_test_runner.py research/swebench/solver/records.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/docker_test_runner.py research/swebench/solver/records.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_localize.py research/tests/swebench/solver/test_swebench_repair.py research/tests/swebench/test_grade_producer.py -q -m "not realmodel and not swebench_harness"`

No `mypy` command: the files are under `research/`.

## observation contract

- The pytest command passes as at `fbddbee4`; the first two files import `docker_test_runner`, the other three `records`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-54 and G4-55; Settled G3 (a "review #N" citation is project history). Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
