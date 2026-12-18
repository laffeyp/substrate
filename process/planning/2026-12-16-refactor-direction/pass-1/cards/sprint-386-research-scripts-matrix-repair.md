# Sprint 386 — plain docstrings, with usage, for `scripts/assay_matrix_run.py` and `scripts/assay_repair_topology_verify.py`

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

Replace the module docstrings of `research/scripts/assay_matrix_run.py` and `research/scripts/assay_repair_topology_verify.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_repair_topology_verify.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.
- Neither script is run: both call models and start containers.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_matrix_run.py`
- `research/scripts/assay_repair_topology_verify.py`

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

### Change 2: `research/scripts/assay_repair_topology_verify.py`, lines 3–9

Old:

```python
"""Verify the REAL substrate coding topology resolves SWE-bench instances — localize -> best-of-N
repair -> first applyable patch, run as an Arm through run_arm_on_case, graded by the official
harness. The substrate producers do the coding (not a function in a shell). Env-gated (git +
Docker + a live model). Slow.

Usage: uv run python research/scripts/assay_repair_topology_verify.py [model] [n] [instance_ids...]
"""
```

New:

```python
"""Runs the repair topology on named SWE-bench instances and prints which ones resolve.

Usage:
    uv run python research/scripts/assay_repair_topology_verify.py [model] [n] [instance_id ...]

`n` is the number of drafts per round. The defaults are qwen3-coder:480b-cloud, 3 drafts, and
the instances astropy__astropy-12907 and django__django-10914.
It stops on the first instance with a ValueError: the case it builds has no payload.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    SWEBENCH_OLLAMA_TIER  rate limits to keep to: local, free, pro or max (default local)
    OLLAMA_BASE_URL       the Ollama server (default http://localhost:11434)
"""
```

### Content assertions

- `grep -Fxq '"""Runs the host and container arms over SWE-bench Lite instances and prints the leaderboard.' research/scripts/assay_matrix_run.py`
- `grep -Fxq '"""Runs the repair topology on named SWE-bench instances and prints which ones resolve.' research/scripts/assay_repair_topology_verify.py`
- `grep -Fxq 'Usage:' research/scripts/assay_matrix_run.py`
- `grep -Fxq 'Usage:' research/scripts/assay_repair_topology_verify.py`
- `grep -Fxq 'It stops on the first instance with a ValueError: the case it builds has no payload.' research/scripts/assay_repair_topology_verify.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_matrix_run.py research/scripts/assay_repair_topology_verify.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_matrix_run.py research/scripts/assay_repair_topology_verify.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_matrix_run.py research/scripts/assay_repair_topology_verify.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_matrix_run.py research/scripts/assay_repair_topology_verify.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, and both import `datasets`, which is not installed, so `py_compile` stands in for a test. The import inside `main` of `assay_repair_topology_verify.py` stays: `ruff-form.toml` does not apply `PLC0415` to `research/`.

`assay_repair_topology_verify.py` does not work today. It builds its case with `payload={}` (line 42), and `_build_solver_arm_from_payload` raises `ValueError` for a payload without `base_checkout` (`research/swebench/matrix.py` lines 197–202). The usage states this. The repair is a behavior change, outside this pass; this card leaves the code as it is.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
