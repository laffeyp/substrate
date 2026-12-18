# Sprint 391 — plain docstrings, with usage, for `scripts/smoke_shim_under_load.py` and `scripts/summarize_wire_check.py`

```yaml
---
id: 391
status: pending
phase: 1
pass_kind: docs
kind: finish
---
```

## scope

Replace the module docstrings of `research/scripts/smoke_shim_under_load.py` and `research/scripts/summarize_wire_check.py` with one plain sentence each, followed by the script's usage. Nothing else in either file changes.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Docstrings (rule 8)"
- `research/scripts/smoke_shim_under_load.py`
- `research/scripts/summarize_wire_check.py`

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

- `research/scripts/smoke_shim_under_load.py`
- `research/scripts/summarize_wire_check.py`

### Change 1: `research/scripts/smoke_shim_under_load.py`, lines 3–48

Old:

```python
"""Behavioral smoke: fire the light topology + fixed rate-limit wrapper + real Ollama on 3-10 Lite
instances.

Sprint 179 (closes external round-2 M5). Between the last live assay run (2026-08-11 20:41)
and now the tree accumulated a postmortem, a halt, two roadmap versions, an audit, a paper,
twelve sprint cards, and twenty-plus modified files. The verifiable-behavior surface moved
zero. Sprint 168's `test_semaphore_released_during_retry_sleep_lets_peer_progress` proves
the semaphore releases in a mock; it does not prove the fix survives 300 real Ollama calls
at Pro tier.

This script fires `swebench_repair_topology` (light) against a small Lite sample using the
current `RateLimitedResponder` (Sprint 168 fix) and the current Ollama endpoint.
Reads the resulting cell records for:

  - `RateLimitAttempted` / `RateLimitGranted` / `RateLimitDenied` / `RateLimitRetried` counts
    per cell — verifies `RateLimitedResponder`'s typed retry choreography lands on the record. NOTE:
    as of Sprint 179 `RateLimitedResponder` does NOT emit these events (roadmap v2 S5.2's
    `RateLimitProducer` will); this smoke instead reads httpx-level 429/503 counts from `ModelUsage`
    errors and from the runner's cell rows' `reason_counts`.
  - `SelectedPatch` present per cell (topology emitted something)
  - grade verdict per cell (harness ran or NO_VERDICT with typed reason)
  - wall-clock per cell

Prints a CSV-shaped summary to stderr so the Architect reads throughput against the fixed
`RateLimitedResponder` before deciding whether Verified pass 1 fires against it or waits for S5.2's
`RateLimitProducer`. Standing rule from Sprint 170's mid-turn note: Verified waits for the
producer; this smoke measures `RateLimitedResponder` to inform the wait, not to substitute for the
producer.

Usage
-----
    SUBSTRATE_SMOKE_N=5 \\
    SUBSTRATE_SMOKE_MODEL=deepseek-v4-pro:cloud \\
    SUBSTRATE_OLLAMA_TIER=pro \\
    OLLAMA_HOST=https://ollama.com \\
    OLLAMA_API_KEY=... \\
    uv run python research/scripts/smoke_shim_under_load.py

Env
---
    SUBSTRATE_SMOKE_N:        instance count (default 5; keep small — this is a smoke)
    SUBSTRATE_SMOKE_MODEL:    the model tag to hit (default "deepseek-v4-pro:cloud")
    SUBSTRATE_OLLAMA_TIER:    "free" | "pro" | "max" | "local" (default "pro")
    SUBSTRATE_SMOKE_OUT:      override output directory under process/smokes/
    OLLAMA_HOST + OLLAMA_API_KEY: Cloud endpoint credentials
"""
```

New:

```python
"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits.

Usage, from the repository root:
    uv run python research/scripts/smoke_shim_under_load.py

Needs the `swebench` extra, git, Docker and an Ollama server.

Environment, all optional:
    SUBSTRATE_SMOKE_N      instances (default 5)
    SUBSTRATE_SMOKE_MODEL  the model (default deepseek-v4-pro:cloud)
    SUBSTRATE_OLLAMA_TIER  rate limits to keep to: local, free, pro or max (default pro)
    SUBSTRATE_SMOKE_OUT    output folder (default process/smokes/<time>_smoke)
    OLLAMA_BASE_URL        the Ollama server (default http://localhost:11434)

The other SWEBENCH_ variables of assay_swebench_confirmatory.py pass through to it, save those
this script sets: LIMIT, TRIALS, MODELS, N, ARMS, CELLS, SCRATCH, OLLAMA_TIER,
SKIP_MODEL_PREFLIGHT, DATASET and SPLIT.
"""
```

### Change 2: `research/scripts/summarize_wire_check.py`, lines 3–23

Old:

```python
"""Summarize a wire-check cells JSONL against the S9 observation contract.

Usage:
    uv run python research/scripts/summarize_wire_check.py <cells.jsonl>

Reads the cells JSONL a confirmatory-runner sweep wrote and reports the four numeric
checks the roadmap v2 § "Sprint 9" observation contract names:

    1. Total cells present / expected (N=300 for Lite, N=500 for Verified).
    2. Verdict distribution: pass / fail / no_verdict; reason_counts across no_verdict rows.
    3. Source distribution: run / salvage / error.
    4. Per-repo cell count + wall-clock spread (the interleaving check — no repo should
       dominate a batch).
    5. Elapsed statistics: min / p50 / p95 / max per-cell wall (seconds).
    6. Model-call statistics: min / p50 / p95 / max per-cell prompt+completion tokens.

The observation contract's boundary-event checks (`RateLimitDenied` count per cell,
`ContainerKilled` count = 0, sustained rate-limit bound) require reading the per-cell
records, not the cells JSONL alone; a follow-on script `summarize_wire_check_boundaries.py`
will read the records for those. The cells file is the fast summary.
"""
```

New:

```python
"""Prints counts and spreads of verdicts, sources, repos, wall time and tokens from a cells file.

Usage:
    uv run python research/scripts/summarize_wire_check.py CELLS

It reads no environment variable. It exits 64 when the file is not given or not found, and 65
when it holds no rows.
"""
```

### Content assertions

- `grep -Fxq '"""Runs the solver arm on a few SWE-bench Lite instances and counts verdicts and rate limits.' research/scripts/smoke_shim_under_load.py`
- `grep -Fxq '"""Prints counts and spreads of verdicts, sources, repos, wall time and tokens from a cells file.' research/scripts/summarize_wire_check.py`
- `grep -Fxq 'Usage, from the repository root:' research/scripts/smoke_shim_under_load.py`
- `grep -Fxq 'Usage:' research/scripts/summarize_wire_check.py`

### Command exit codes

Each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check research/scripts/smoke_shim_under_load.py research/scripts/summarize_wire_check.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check research/scripts/smoke_shim_under_load.py research/scripts/summarize_wire_check.py`
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml research/scripts/smoke_shim_under_load.py research/scripts/summarize_wire_check.py`
- `uv run --locked --extra dev --python 3.12 python -m py_compile research/scripts/smoke_shim_under_load.py research/scripts/summarize_wire_check.py`

## observation contract

Not required: no behavior changes.

## done criteria

Each file opens with the sentence and usage above, and every command returns 0.

## notes

No test imports either script, so `py_compile` stands in for one. The old texts cite sprints and roadmap parts and name `summarize_wire_check_boundaries.py`, which does not exist. The old usage named `OLLAMA_HOST` and `OLLAMA_API_KEY`; the code reads neither, only `OLLAMA_BASE_URL` (`src/substrate/models/ollama/connection.py`). The strings printed by `smoke_shim_under_load.py` (lines 214–223 today) also name a sprint; they are program output, not a docstring, and this card leaves them.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Assertions and commands are runnable.
- [x] No observation contract is needed.
- [x] At most two files, one concept.
