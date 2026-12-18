# Sprint 386 — finish `scripts/assay_matrix_run.py` and delete `scripts/assay_repair_topology_verify.py`

```yaml
---
id: 386
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstring of `research/scripts/assay_matrix_run.py` with one plain sentence, followed by the script's usage; nothing else in that file changes. Delete `research/scripts/assay_repair_topology_verify.py`, which cannot run and which nothing uses (`../standards/python-form.md`, rule 11: "code nobody uses is deleted").

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rules 8 and 11
- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_repair_topology_verify.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- In `assay_matrix_run.py` only the module docstring changes; every import, name and statement stays.
- No script is run: they call models and start containers.
- No other file is deleted, and no name the deleted script imported is removed.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_repair_topology_verify.py` — removed with `git rm research/scripts/assay_repair_topology_verify.py`

### Change 1: `research/scripts/assay_matrix_run.py`, lines 3–9

Old:

```python
"""Run the SWE-bench matrix: host + container backends as Arms over a frozen repo-spanning set,
graded by the official harness, compared with the real assay stats (paired McNemar/bootstrap + power
floor). Prints the leaderboard. Env-gated (Docker + a live model). Slow — each (arm x case) is a
real solve + grade.

Usage: uv run python research/scripts/assay_matrix_run.py [n] [model] [trials]
"""
```

New:

```python
"""Runs the host and container arms over SWE-bench Lite instances and prints the leaderboard.

Usage:
    uv run python research/scripts/assay_matrix_run.py [n] [model] [trials]

The defaults are 5 instances, qwen3-coder:480b-cloud and 1 trial.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Step 2: delete `research/scripts/assay_repair_topology_verify.py`

Run `git rm research/scripts/assay_repair_topology_verify.py`. The whole file, 71 lines, goes.

### Content assertions

- `grep -Fxq '"""Runs the host and container arms over SWE-bench Lite instances and prints the leaderboard.' research/scripts/assay_matrix_run.py`
- `grep -Fxq 'Usage:' research/scripts/assay_matrix_run.py`
- `test ! -e research/scripts/assay_repair_topology_verify.py`
- `sh -c '! git grep -q assay_repair_topology_verify -- . ":!process"'`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_matrix_run.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_matrix_run.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_matrix_run.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_matrix_run.py`

## observation contract

Not required: no behavior that works today changes.

## done criteria

`assay_matrix_run.py` opens with the sentence and usage above, `assay_repair_topology_verify.py` is gone, and every command returns 0.

## notes

No test imports `assay_matrix_run.py`, and it imports `datasets`, which is not installed, so `py_compile` stands in for a test.

`assay_repair_topology_verify.py` stops on its first instance: it builds the case with `payload={}` (line 42), and `_build_solver_arm_from_payload` in `research/swebench/matrix.py` raises `ValueError` for a payload without `base_checkout`. No code, test or current document in substrate names it; the mentions left are in `process/`: the BLACKBOARD, the archive, and planning. `assay_swebench_run.py` and `assay_swebench_confirmatory.py` run the same repair topology on cases made by `prepare_swebench_case`.

Every name it imports has another user: `run_arm_on_case`, `Case`, `FULL`, `swebench_record_oracle`, `swebench_repair_arm`, `safe_case_id`. Nothing else goes with it.

substrate-ui holds one live mention: `scripts/baselines/names.json` line 594 lists the file with the count 1. `scripts/check_names.py` there reports a baseline entry whose file is gone, so that check fails until the line is removed. This card does not change the other repository.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept: the matrix and repair scripts brought to the standard.
