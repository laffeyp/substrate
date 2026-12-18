# Sprint 384 — plain docstrings, with usage, for `scripts/agency_assay.py` and `scripts/bench_coding.py`

```yaml
---
id: 384
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/agency_assay.py` and `research/scripts/bench_coding.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/agency_assay.py`
- `research/scripts/bench_coding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Only the module docstring changes in each file; every import, name and statement stays.
- Neither script is run: both call models.

## artifact contract

### Files created

- none

### Files modified

- `research/scripts/agency_assay.py`
- `research/scripts/bench_coding.py`

### Change 1: `research/scripts/agency_assay.py`, lines 4–17

Old:

```python
"""Agency assay — run one task across models and score each run's TRAJECTORY, not its artifact.

This measures the thing SWE-bench structurally can't (RESEARCH R-13): did the model actually run its
code, react to failures, and report honestly — the loop that separates an agent from a
code-completer. Each model drives the real tool loop on the same task; the run RECORD is the
trajectory, and `score_agency` reads it into a 0-100 score + a label (VERIFIED / ATTEMPTED /
NO_VERIFY / NO_ENGAGE), orthogonal to whether the produced artifact is correct. Prints an agency
leaderboard.

Usage: `uv run python research/scripts/agency_assay.py --model kimi-k2.6:cloud
--model qwen3-coder:480b-cloud [--think] [--task ...]`. Ollama must be running with the models
available. n=1 per model — these are behaviour classes, not rates; run repeatedly to turn classes
into rates.
"""
```

New:

```python
"""Runs tool-loop tasks across Ollama models and prints each model's agency scores or rates.

Usage:
    uv run python research/scripts/agency_assay.py --model MODEL [--model MODEL ...]
        [--suite | --task TEXT] [--repeats N] [--max-steps N] [--max-tokens N]
        [--timeout SECONDS] [--think] [--out DIR] [--keep-records DIR]

It prints scores for one run per model, and rates when --repeats is above 1 (default 1). Each
run's score goes to a JSONL file under --out (default process/runs/benches/agency).

Needs an Ollama server that holds the models.

Environment:
    OLLAMA_BASE_URL  the Ollama server (default http://localhost:11434)
"""
```

### Change 2: `research/scripts/bench_coding.py`, lines 3–28

Old:

```python
"""The firewalled coding A/B — concurrent, RESUMABLE, trial-powered. The legible run, made robust.

CONTROL = a strong single model (the bar to erode; defaults to the 480B cloud coder). Arms ablate
orchestration over weaker/free LOCAL models: single weak / weak ensemble no-correction / full
ensemble + correction. The agent iterates on the DEV tests; the oracle grades on disjoint HELD-OUT
tests (the firewall). Headline = the TOST equivalence verdict on `full` vs the strong control at a
MEANINGFUL margin (±0.10). Output quality only; tokens/time are measurements, never money.

Robustness (the lesson from the all-or-nothing first run):
  - INCREMENTAL: every cell's outcome is appended to BENCH_CELLS (a JSONL) the moment it finishes,
    so a kill/crash/interrupt never loses completed work.
  - RESUMABLE: on start, cells already in the JSONL are skipped — re-running continues, never
    restarts.
  - SALVAGE: BENCH_SALVAGE=<old scratch dir> re-grades finished records from disk (NO model calls —
    just the held-out gate), so a re-run only spends models on cells never reached.
  - TIMEOUT: each cell is bounded by BENCH_RUN_TIMEOUT (a hung model/gate can't stall the sweep).
  - The report is built from the JSONL, so `… report` rebuilds it from whatever has completed,
    anytime.

    BENCH_TRIALS=10 uv run python research/scripts/bench_coding.py   # run/continue the sweep
    uv run python research/scripts/bench_coding.py report            # rebuild the report from the
                                                                     JSONL

Env: BENCH_STRONG, BENCH_WEAK (comma-sep), BENCH_TRIALS, BENCH_CONCURRENCY, BENCH_MARGIN,
BENCH_LIMIT, BENCH_CELLS, BENCH_SALVAGE, BENCH_SCRATCH, BENCH_RUN_TIMEOUT.
"""
```

New:

```python
"""Runs the firewalled coding assay, resuming from its cells file, and prints the report.

Usage:
    uv run python research/scripts/bench_coding.py           # run or continue, then report
    uv run python research/scripts/bench_coding.py report    # rebuild the report from the cells

Needs an Ollama server that holds the models, except for `report`.

Environment, all optional:
    BENCH_STRONG       the control model (default qwen3-coder:480b-cloud)
    BENCH_WEAK         comma-separated weak models (default llama3:8b,qwen2.5:7b-instruct)
    BENCH_TRIALS       trials per arm and problem (default 10)
    BENCH_CONCURRENCY  cells run at once (default 8)
    BENCH_MARGIN       equivalence margin (default 0.10); `report` uses the recorded margin
    BENCH_LIMIT        use only the first N problems (default all)
    BENCH_RUN_TIMEOUT  seconds allowed per cell (default 240)
    BENCH_CELLS        cells file (default process/runs/benches/coding/coding_cells.jsonl)
    BENCH_SCRATCH      folder for new run records (default /tmp)
    BENCH_SALVAGE      folder of finished records to grade again without model calls
    OLLAMA_BASE_URL    the Ollama server (default http://localhost:11434)
"""
```

### Content assertions

- `grep -Fxq "\"\"\"Runs tool-loop tasks across Ollama models and prints each model's agency scores or rates." research/scripts/agency_assay.py`
- `grep -Fxq "run's score goes to a JSONL file under --out (default process/runs/benches/agency)." research/scripts/agency_assay.py`
- `grep -Fxq '"""Runs the firewalled coding assay, resuming from its cells file, and prints the report.' research/scripts/bench_coding.py`
- `grep -Fxq 'Usage:' research/scripts/agency_assay.py`
- `grep -Fxq 'Usage:' research/scripts/bench_coding.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/agency_assay.py research/scripts/bench_coding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/agency_assay.py research/scripts/bench_coding.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/agency_assay.py research/scripts/bench_coding.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/agency_assay.py research/scripts/bench_coding.py`

## observation contract

Not required: no run behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, so `py_compile` stands in for one. `agency_assay.py` passes `__doc__` to `argparse` (line 180 today), so its `--help` description becomes the new docstring; each option keeps its own help. Each option and variable above is read in the code: `agency_assay.py` lines 181–200, `bench_coding.py` lines 52–64 and 250, and `OLLAMA_BASE_URL` in `src/substrate/models/ollama/connection.py`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
