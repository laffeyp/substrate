# Sprint 375 — one-sentence docstrings for `swebench/solver/docker_test_runner.py` and `swebench/solver/select_regression.py`

```yaml
---
id: 375
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/swebench/solver/docker_test_runner.py` and `research/swebench/solver/select_regression.py` with one plain sentence each. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/swebench/solver/docker_test_runner.py`
- `research/swebench/solver/select_regression.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/solver/docker_test_runner.py`
- `research/swebench/solver/select_regression.py`

### Change 1: `research/swebench/solver/docker_test_runner.py`, lines 3–15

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

### Change 2: `research/swebench/solver/select_regression.py`, lines 3–33

Old:

```python
"""SELECT regression-set choice — the firewall-clean, deterministic test picker (finding 17b, review
#65).

The problem (review #65): at base_commit the repo's existing tests encode the OLD (buggy) behavior,
and the fixed-behavior tests (FAIL_TO_PASS) are absent. So "run every existing test" PENALIZES a
correct patch that intentionally changes buggy-but-tested behavior — those tests fail though the
patch is right. A naive "passed-before -> must-pass-after" baseline has the same flaw. The fix
(Agentless's step) is to use as the regression set only the tests UNRELATED to the issue.

This v1 is a DETERMINISTIC proximity heuristic, not a model call (review #65: the regression set is
a SELECTOR input, not the grade — a mis-pick lowers selection quality but can't poison the oracle
verdict, so don't over-engineer; make a model picker a MEASURED upgrade later, same recall@k
discipline). A test file is "related to the change" — and therefore EXCLUDED from the regression set
— if any of:
  - the candidate patch touches it directly (it's a test the fix edits),
  - it shares a directory with a file the patch touches,
  - its name stem matches a touched source file's stem (test_blueprints.py ~
    src/flask/blueprints.py) — the common test<->module pairing, the signal directory alone misses
    when tests live in a separate tree.

THE FIREWALL (precise — review #69): this is firewall-clean on test SELECTION-BY-CONTENT and on the
solver's localize/repair — the candidate `model_patch` and the repo `test_files` come from the
CHECKOUT, never the PASS_TO_PASS field, and the eval_script's test selection is never reused. It is
HARNESS-ASSISTED on the regression FILE-SET: `exclude` is the held-out `test_patch` file PATHS
(grade metadata — path-only, never reaching the solver, so not a teach-to-the-test leak), used to
drop issue-related test files that PROXIMITY MISSES (non-co-located). That modestly spares a correct
patch from a test a self-contained solver couldn't know to skip. `exclude_delta` measures exactly
how often that assist bites per instance, so the advantage is disclosed, not silent (don't report a
flat "firewall-clean" rate). A separate runtime filter (passed-at-base) is applied where the tests
actually run; this module only chooses WHICH test files are eligible.
"""
```

New:

```python
"""Picks the regression test files unrelated to a patch, and builds their test command."""
```

### Content assertions

- `grep -Fxq "\"\"\"Runs an instance's tests in its SWE-bench container with a candidate patch applied.\"\"\"" research/swebench/solver/docker_test_runner.py`
- `grep -Fxq '"""Picks the regression test files unrelated to a patch, and builds their test command."""' research/swebench/solver/select_regression.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/solver/docker_test_runner.py research/swebench/solver/select_regression.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/solver/docker_test_runner.py research/swebench/solver/select_regression.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/swebench/solver/docker_test_runner.py research/swebench/solver/select_regression.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/solver/test_container_events.py research/tests/swebench/solver/test_swebench_select_docker.py research/tests/swebench/solver/test_swebench_select_regression.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the one sentence above, and every command returns 0.

## notes

The old texts cite reviews and a finding. `test_container_events.py` reads the source of `docker_test_runner.py` for three event names and the string `"container"`; all four stand in the code below the docstring.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
