# Sprint 387 — plain docstrings, with usage, for `scripts/assay_swebench_run.py` and `scripts/solve_instance.py`

```yaml
---
id: 387
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/assay_swebench_run.py` and `research/scripts/solve_instance.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_swebench_run.py`
- `research/scripts/solve_instance.py`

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

- `research/scripts/assay_swebench_run.py`
- `research/scripts/solve_instance.py`

### Change 1: `research/scripts/assay_swebench_run.py`, lines 3–11

Old:

```python
"""Run a REAL model over a SET of SWE-bench instances spanning multiple repos — the actual
benchmark, no answers handed over. Reports, honestly: which instances could even be ATTEMPTED (the
per-repo setup must succeed — non-pytest repos like django RAISE today), which RESOLVED, and what
broke. This is the start of running the full SWE-bench, not a cherry-picked smoke; expect breakage
on non-flask repos.

Usage: uv run python research/scripts/assay_swebench_run.py [n_instances] [model]
Env-gated (git + Docker + image pulls + a live model). Slow.
"""
```

New:

```python
"""Runs the solver arm on SWE-bench Lite instances across repos and prints which resolve.

Usage:
    uv run python research/scripts/assay_swebench_run.py [n_instances] [model]

The defaults are 8 instances and qwen3-coder:480b-cloud.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Change 2: `research/scripts/solve_instance.py`, lines 3–15

Old:

```python
"""EXPLORATORY real-MODEL solve of ONE SWE-bench instance through `swebench_repair_topology` (review
#69 NET: keep the first real-model solve EXPLORATORY — a single instance, NOT a reported
resolve-rate; the power gates + the exclude-disclosure gate the RATE, not this).

A real Ollama coder model localizes + drafts SEARCH/REPLACE edits; the topology emits the first
patch that applied; the swebench Docker oracle grades it. There is no in-topology test selection
(retired, sprint 451; the harness grades). Banks recall@k (did localization even contain the gold
files — a localization miss is attributable, #61). Real, slow, env-gated (Docker + the cached
image + a live Ollama). Run on the Architect's box, never CI.

Usage: uv run python research/scripts/solve_instance.py [instance_id] [model]
       (defaults: pallets__flask-4045, qwen2.5-coder:7b)
"""
```

New:

```python
"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker.

Usage:
    uv run python research/scripts/solve_instance.py [instance_id] [model]

The defaults are pallets__flask-4045 and qwen2.5-coder:7b.
Needs the `swebench` extra, git, Docker and an Ollama server.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Content assertions

- `grep -Fxq '"""Runs the solver arm on SWE-bench Lite instances across repos and prints which resolve.' research/scripts/assay_swebench_run.py`
- `grep -Fxq '"""Solves one SWE-bench instance with a real Ollama model and grades the chosen patch in Docker.' research/scripts/solve_instance.py`
- `grep -Fxq 'Usage:' research/scripts/assay_swebench_run.py`
- `grep -Fxq 'Usage:' research/scripts/solve_instance.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_swebench_run.py research/scripts/solve_instance.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_swebench_run.py research/scripts/solve_instance.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_swebench_run.py research/scripts/solve_instance.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_swebench_run.py research/scripts/solve_instance.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, and both import `datasets`, which is not installed, so `py_compile` stands in for a test. The old text of `solve_instance.py` cites a sprint and two reviews.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
