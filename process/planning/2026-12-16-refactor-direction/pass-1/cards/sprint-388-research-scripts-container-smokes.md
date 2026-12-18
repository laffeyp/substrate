# Sprint 388 — plain docstrings, with usage, for `scripts/assay_container_smoke.py` and `scripts/smoke_container_arm_n5.py`

```yaml
---
id: 388
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/assay_container_smoke.py` and `research/scripts/smoke_container_arm_n5.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_container_smoke.py`
- `research/scripts/smoke_container_arm_n5.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.
- Neither script is run: both start containers.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_container_smoke.py`
- `research/scripts/smoke_container_arm_n5.py`

### Change 1: `research/scripts/assay_container_smoke.py`, lines 3–5

Old:

```python
"""Live smoke of the container backend on flask-4045: env works, network is OFF (lockdown), an edit
lands in /testbed, the in-container diff captures it, and the baseline (pre-edit) diff is clean.
Env-gated."""
```

New:

```python
"""Checks that a flask-4045 container runs, has no network, and shows an edit in its diff.

Usage:
    uv run python research/scripts/assay_container_smoke.py

It takes no arguments and needs Docker. It exits 0 when every check holds and 3 when one fails,
and raises when the container does not start.
"""
```

### Change 2: `research/scripts/smoke_container_arm_n5.py`, lines 3–40

Old:

```python
"""Behavioral smoke: `container_arm` against 5 Lite instances, read the record.

Sprint 180 (closes external round-2 R1). The paper cites `container_arm` in three places
as the same-boundary counter-experiment that grounds the natural-experiment claim:
`container_arm` touches the same six external boundaries as the failing solver topology
and works. `container_arm` has been in the matrix since 2026-08-11 (commit 2f311d6); no
assay run has isolated its resolve rate. No sprint declares an observation contract for
it beyond `assert producer_kinds == ["solve"]`.

This script fires `container_arm` on 5 Lite instances and reads the resulting record for:

  - `SelectedPatch` present per cell — the arm emitted its output
  - grade verdict per cell — the harness graded the patch
  - `RateLimitAttempted` shape at the boundary — same signal Sprint 179's rate-limit smoke reads
  - resolve rate — `passes / (attempted - no_verdict)` on the sample

A five-instance smoke does not produce a confirmatory number; a resolve rate on n=5 has a
95% CI of roughly ±40 points. The point is not statistical: it is to prove `container_arm`
runs cleanly under the same boundaries as the repair topology, which is what the paper's
natural-experiment argument turns on.

Two possible outcomes:
1. Clean record with `SelectedPatch` on every cell and verdicts landing → the paper's
   natural-experiment claim gets its first evidence beyond a shape check.
2. Failures land on the record with typed reasons → the natural-experiment claim
   falsifies, and the paper's § 2 argument needs the caveat.

Either way the paper stops leaning on `container_arm` without evidence.

Usage
-----
    SUBSTRATE_ARM_N=5 \\
    SUBSTRATE_ARM_MODEL=deepseek-v4-pro:cloud \\
    SUBSTRATE_OLLAMA_TIER=pro \\
    OLLAMA_HOST=https://ollama.com \\
    OLLAMA_API_KEY=... \\
    uv run python research/scripts/smoke_container_arm_n5.py
"""
```

New:

```python
"""Runs the SWE-bench matrix on a few Lite instances and prints the container arm's results.

Usage, from the repository root:
    uv run python research/scripts/smoke_container_arm_n5.py

Needs the `swebench` extra, git, Docker and an Ollama server.

Environment, required by the matrix:
    SWEBENCH_ENSEMBLE      comma-separated models of the ensemble arm
    SWEBENCH_K             drafts of the matched-compute arm, 1 or more

Environment, optional:
    SUBSTRATE_ARM_N        instances (default 5)
    SUBSTRATE_ARM_MODEL    the model (default deepseek-v4-pro:cloud)
    SUBSTRATE_OLLAMA_TIER  rate limits to keep to: local, free, pro or max (default pro)
    SUBSTRATE_ARM_OUT      output folder (default process/smokes/<time>_container_arm_n<N>)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)

The other SWEBENCH_ variables of assay_swebench_confirmatory.py pass through to it, save those
this script sets: LIMIT, TRIALS, MODELS, ARMS, CELLS, SCRATCH, OLLAMA_TIER, DATASET and SPLIT.
"""
```

### Content assertions

- `grep -Fxq '"""Checks that a flask-4045 container runs, has no network, and shows an edit in its diff.' research/scripts/assay_container_smoke.py`
- `grep -Fxq "\"\"\"Runs the SWE-bench matrix on a few Lite instances and prints the container arm's results." research/scripts/smoke_container_arm_n5.py`
- `grep -Fxq 'Usage:' research/scripts/assay_container_smoke.py`
- `grep -Fxq 'Usage, from the repository root:' research/scripts/smoke_container_arm_n5.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_container_smoke.py research/scripts/smoke_container_arm_n5.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_container_smoke.py research/scripts/smoke_container_arm_n5.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_container_smoke.py research/scripts/smoke_container_arm_n5.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_container_smoke.py research/scripts/smoke_container_arm_n5.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, so `py_compile` stands in for one. The old text of `smoke_container_arm_n5.py` cites two sprints, a review round and a section mark. The script sets `SWEBENCH_ARMS=matrix`, so it runs every arm and prints the rows of `tool_loop_container`; the new sentence says so. `build_arms_for_mode` (`research/swebench/confirmatory.py` lines 234–238, as card 377 leaves the file) exits unless `SWEBENCH_ENSEMBLE` and `SWEBENCH_K` are set, which the old usage left out. The old usage named `OLLAMA_HOST` and `OLLAMA_API_KEY`; the code reads neither, only `OLLAMA_BASE_URL` (`src/substrate/models/ollama/connection.py`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
