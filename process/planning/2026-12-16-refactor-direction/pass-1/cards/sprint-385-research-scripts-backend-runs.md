# Sprint 385 — plain docstrings, with usage, for `scripts/assay_container_run.py` and `scripts/assay_host_run.py`

```yaml
---
id: 385
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/assay_container_run.py` and `research/scripts/assay_host_run.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_container_run.py`
- `research/scripts/assay_host_run.py`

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

- `research/scripts/assay_container_run.py`
- `research/scripts/assay_host_run.py`

### Change 1: `research/scripts/assay_container_run.py`, lines 3–7

Old:

```python
"""Container-backend score: run the executing agent over the SAME repo-spanning set as the host
backend, to compare. Real model, live containers, official grading. Env-gated, slow.

Usage: uv run python research/scripts/assay_container_run.py [n] [model] [max_steps]
"""
```

New:

```python
"""Solves SWE-bench Lite instances with the container agent and prints how many resolve.

Usage:
    uv run python research/scripts/assay_container_run.py [n] [model] [max_steps]

The defaults are 5 instances, qwen3-coder:480b-cloud and 8 steps.
Needs the `swebench` extra, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Change 2: `research/scripts/assay_host_run.py`, lines 3–9

Old:

```python
"""First HONEST score: run the host-backend coding step over a SET of real SWE-bench instances
spanning repos, with a real model, no answers handed over, and grade each with the official harness.
Reports the real resolved count (expected low). Env-gated (git + Docker + image pulls + a live
model). Slow.

Usage: uv run python research/scripts/assay_host_run.py [n_instances] [model]
"""
```

New:

```python
"""Solves SWE-bench Lite instances with the host backend and prints how many resolve.

Usage:
    uv run python research/scripts/assay_host_run.py [n_instances] [model]

The defaults are 5 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Content assertions

- `grep -Fxq '"""Solves SWE-bench Lite instances with the container agent and prints how many resolve.' research/scripts/assay_container_run.py`
- `grep -Fxq '"""Solves SWE-bench Lite instances with the host backend and prints how many resolve.' research/scripts/assay_host_run.py`
- `grep -Fxq 'Usage:' research/scripts/assay_container_run.py`
- `grep -Fxq 'Usage:' research/scripts/assay_host_run.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_container_run.py research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_container_run.py research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_container_run.py research/scripts/assay_host_run.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_container_run.py research/scripts/assay_host_run.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, and both import `datasets`, which is not installed, so `py_compile` stands in for a test.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
