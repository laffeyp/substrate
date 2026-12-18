# Sprint 389 — plain docstrings, with usage, for `scripts/assay_swebench_confirmatory.py` and `scripts/assay_watchdog.py`

```yaml
---
id: 389
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/assay_swebench_confirmatory.py` and `research/scripts/assay_watchdog.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/assay_swebench_confirmatory.py`
- `research/scripts/assay_watchdog.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.
- Neither script is run: the first calls models and starts containers.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/assay_swebench_confirmatory.py`
- `research/scripts/assay_watchdog.py`

### Change 1: `research/scripts/assay_swebench_confirmatory.py`, lines 3–52

Old:

```python
"""The confirmatory SWE-bench runner.

Sprint 199b (roadmap v2 S7b) rewrites the runner around `assay.run.run_suite_with_salvage`
(Sprint 199) — the generic per-cell orchestrator. The pre-Sprint-199b runner reimplemented
concurrency, salvage, per-cell wall-clock, classifier dispatch, and row-write serialization
inline; that inline loop is gone. The runner now owns the SWE-bench-specific pieces
(dataset load, prep + firewall + image pull, cases sidecar, meta.json, resume with
foreign-config guard, model preflight, classifier taxonomy, JSONL row shape, BATCH_GRADE
opt-in) and hands the cell loop to `run_suite_with_salvage(...)`.

Env (all optional; defaults are a smoke slice — the real confirmatory run sets
`SWEBENCH_MODELS`, `SWEBENCH_LIMIT=300`, and `SWEBENCH_TRIALS=3`):

    SWEBENCH_MODELS       comma-sep model ids (default: "llama3.2:1b" — Sprint 160 requires
                          this to be explicitly set; the 1B default reports near-zero on Lite)
    SWEBENCH_N            best-of-N drafters per case (default: 3)
    SWEBENCH_LIMIT        cap instance count (default: 3 — smoke slice; 0 for the full split)
    SWEBENCH_TRIALS       trials per (arm, case) (default: 1)
    SWEBENCH_CONCURRENCY  concurrent cells (default: 8)
    SWEBENCH_ROLE         arm role: baseline | ablation | full (default: "full")
    SWEBENCH_ARM_NAME     arm name written to cells (default: "swebench_solver")
    SWEBENCH_CELLS        cells JSONL path (default:
                          "process/runs/assays/smoke/swebench_cells.jsonl")
    SWEBENCH_SCRATCH      per-cell record roots (default: "process/assay_smoke/records/")
    SWEBENCH_DATASET      HuggingFace dataset (default: "princeton-nlp/SWE-bench_Verified")
    SWEBENCH_SPLIT        dataset split (default: "test")
    SWEBENCH_MARGIN       pre-registered equivalence margin (default: 0.10)
    SWEBENCH_CONTROL      control arm name for delta framing
    SWEBENCH_RUN_TIMEOUT  per-cell wall-clock ceiling in seconds (default: 1800). Sprint 198
                          derives the ACTUAL cell timeout as `min(RUN_TIMEOUT,
                          timeout_for_instance(instance_id))` — sympy cells get 90 min,
                          small repos get 10.
    SWEBENCH_SALVAGE      salvage directory — regrade finished records without model calls
    SWEBENCH_ARMS         "solver" (single arm) | "pass1" (ensemble) | "matrix" (5 arms) |
                          "solve_and_grade" (Sprint 197's log-projection path; the 4 repair
                          arms, container_arm excluded)
    SWEBENCH_ENSEMBLE     comma-sep model ids for the ensemble arm
    SWEBENCH_K            K value for baseline_matched_compute
    SWEBENCH_SKIP_BASE_PYTEST  skip the base-repo pytest step in prepare_swebench_case
                          (default: on for any dataset name containing "Verified")
    SWEBENCH_PREPULL_IMAGES  pre-pull every unique instance image before prep (default: 1)

Usage:

    uv run python research/scripts/assay_swebench_confirmatory.py            # run/continue
    uv run python research/scripts/assay_swebench_confirmatory.py report     # rebuild from cells

Env-gated: needs git + Docker + swebench eval images pullable + Ollama live for the listed
models (or a deterministic responder for smoke).
"""
```

New:

```python
"""Runs the confirmatory SWE-bench assay over a dataset, or rebuilds its report from the cells.

Usage:
    uv run python research/scripts/assay_swebench_confirmatory.py           # run or continue
    uv run python research/scripts/assay_swebench_confirmatory.py report    # rebuild the report

Needs the `swebench` extra, and for a run git, Docker and an Ollama server.

Environment, all optional unless a line says otherwise:
    SWEBENCH_MODELS        comma-separated models (default llama3.2:1b)
    SWEBENCH_N             drafts per case (default 3)
    SWEBENCH_LIMIT         instances to take, 0 for all (default 3)
    SWEBENCH_INSTANCE_IDS  comma-separated instances to keep, before the limit (default all)
    SWEBENCH_TRIALS        trials per arm and case (default 1)
    SWEBENCH_CONCURRENCY   cells run at once (default 8)
    SWEBENCH_ARMS          solver, pass1, matrix or solve_and_grade (default solver)
    SWEBENCH_ROLE          the solver arm's role: baseline, ablation, placebo or full (default
                           full)
    SWEBENCH_ARM_NAME      the solver arm's name (default swebench_solver)
    SWEBENCH_ENSEMBLE      comma-separated ensemble models; required unless ARMS is solver
    SWEBENCH_K             matched-compute drafts; required by matrix and solve_and_grade
    SWEBENCH_TOOL_STEPS    steps of the container arm (default 8)
    SWEBENCH_REPRO_K       accepted, and changes nothing today
    SWEBENCH_CONTROL       the control arm (default: the arm name for solver,
                           single_draft_baseline for matrix and solve_and_grade); pass1
                           ignores it and uses its only arm
    SWEBENCH_MARGIN        equivalence margin (default 0.10)
    SWEBENCH_PREG          pre-registration file the arms must match (default none)
    SWEBENCH_DATASET       dataset (default princeton-nlp/SWE-bench_Verified)
    SWEBENCH_SPLIT         split (default test)
    SWEBENCH_CELLS         cells file (default process/runs/assays/smoke/swebench_cells.jsonl)
    SWEBENCH_SCRATCH       folder of run records (default process/runs/assays/smoke/records)
    SWEBENCH_SALVAGE       folder of finished records to grade again without model calls
    SWEBENCH_RUN_TIMEOUT   most seconds per cell (default 1800); a repository's lower limit in
                           research/swebench/swebench_timeouts.json wins
    SWEBENCH_SKIP_BASE_PYTEST      1 skips the base test run (default 1 for a Verified dataset)
    SWEBENCH_PREPULL_IMAGES        1 pulls every image first (default 1)
    SWEBENCH_BATCH_GRADE           1 grades, in one call after the run, every cell whose record
                                   in SWEBENCH_SCRATCH has a patch, and writes those verdicts
                                   over the cells (default 0); a salvaged cell's record stays in
                                   SWEBENCH_SALVAGE and is not graded; with solve_and_grade the
                                   cells are graded twice
    SWEBENCH_SKIP_MODEL_PREFLIGHT  1 skips the check that each model answers (default 0); the
                                   check always asks 127.0.0.1:11434
    SWEBENCH_OLLAMA_TIER   rate limits to keep to: local, free, pro or max (default local)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)
"""
```

### Change 2: `research/scripts/assay_watchdog.py`, lines 3–29

Old:

```python
"""Watchdog for a running SWE-bench confirmatory sweep.

Polls the cells JSONL every INTERVAL seconds and prints a one-line health report:
  - progress: (n_cells / expected)
  - rate: cells/min
  - resolve: passed / total
  - no_patch_rate: cells whose detail says "no model_patch on the record" — the systemic-model-
    failure signature that pass 1 hit at 89% (three cloud tags returned HTTP 400 silently, so
    every drafter died and the topology quiesced without a SelectedPatch; the runner then graded
    the empty patch as not-resolved and the resolve rate was zero-with-no-alarm)
  - error_rate: cells with source="error" — the typed-flake taxonomy landed in cells rather than
    halting the sweep
  - repos: current per-repo breakdown of processed instances (so you can see one repo is stuck)
  - active docker: how many docker run/pull sub-processes exist right now (idle-worker signal)
  - active git: how many git clone sub-processes exist right now (mother-clone or per-instance)

Fails LOUD if:
  - the running process has died (no `assay_swebench_confirmatory.py` in ps)
  - no_patch_rate exceeds NO_PATCH_HALT_THRESHOLD (default 0.5) after MIN_CELLS_FOR_HALT cells
  - the cells file has not grown in STALL_SECONDS (default 900 = 15 min)

Usage:
  uv run python research/scripts/assay_watchdog.py path/to/cells.jsonl [--interval=300] [--tail]

--tail streams status forever until Ctrl-C. Without --tail it prints one report and exits — good
for cron-driven pings. Env-free; reads only the cells file, ps, and the pass1 directory.
"""
```

New:

```python
"""Reports a running SWE-bench sweep's health from its cells file and exits nonzero on a halt.

Usage:
    uv run python research/scripts/assay_watchdog.py CELLS [--interval SECONDS] [--tail]

Without --tail it prints one report and exits, with 1 on a halt. With --tail it prints a report
every interval (default 300 seconds) until a halt, and then exits with 2.

It halts when the cells file holds rows and one of these is true:
    the confirmatory runner is not running
    over 85% of at least 40 cells, across at least 3 repositories, carry no patch
    the cells file has not changed for 1800 seconds

It reads no environment variable.
"""
```

### Content assertions

- `grep -Fxq '"""Runs the confirmatory SWE-bench assay over a dataset, or rebuilds its report from the cells.' research/scripts/assay_swebench_confirmatory.py`
- `grep -Fxq "\"\"\"Reports a running SWE-bench sweep's health from its cells file and exits nonzero on a halt." research/scripts/assay_watchdog.py`
- `grep -Fxq 'Usage:' research/scripts/assay_swebench_confirmatory.py`
- `grep -Fxq 'Usage:' research/scripts/assay_watchdog.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/assay_swebench_confirmatory.py research/scripts/assay_watchdog.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/assay_swebench_confirmatory.py research/scripts/assay_watchdog.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/assay_swebench_confirmatory.py research/scripts/assay_watchdog.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/assay_swebench_confirmatory.py research/scripts/assay_watchdog.py`
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench/test_image_pull_events.py research/tests/swebench/test_confirmatory_runner_exception_scope.py research/tests/swebench/test_per_cell_timeout.py`

## observation contract

Not required: no run behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

The three tests read the source of `assay_swebench_confirmatory.py`; what they look for stands in the code below the docstring. `assay_watchdog.py` passes the first line of `__doc__` to `argparse` (line 118 today), so its `--help` description becomes the new sentence. The old texts cite five sprints and state defaults the code no longer has: the scratch folder, the no-patch threshold (0.85 in the code) and the stall limit (1800 in the code). The new usage is taken from the code: lines 103–127, 285 and 412–447 of the runner, the roles in `research/assay/suite.py` lines 28–32 (as card 367 leaves the file), the salvage branch of `run_suite_with_salvage` in `research/assay/run.py`, `build_arms_for_mode` and `preflight_models` in `research/swebench/confirmatory.py`, `ollama_quota_from_environment` in `research/swebench/matrix.py`, and lines 42–45 and 103–137 of the watchdog. It adds eight variables the old text left out: `SWEBENCH_INSTANCE_IDS`, `SWEBENCH_TOOL_STEPS`, `SWEBENCH_REPRO_K`, `SWEBENCH_PREG`, `SWEBENCH_BATCH_GRADE`, `SWEBENCH_SKIP_MODEL_PREFLIGHT`, `SWEBENCH_OLLAMA_TIER` and `OLLAMA_BASE_URL`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
