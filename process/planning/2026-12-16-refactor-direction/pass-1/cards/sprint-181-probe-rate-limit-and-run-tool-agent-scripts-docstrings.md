# Sprint 181 — the rate-limit probe and tool-agent scripts open with one plain sentence

```yaml
---
id: 181
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 073 changes line 29 of `scripts/run_tool_agent.py` and leaves its docstring as quoted below; no card before this one changes `scripts/probe_provider_rate_limit.py`.

## scope

Replace the module docstrings of `scripts/probe_provider_rate_limit.py` (which cites sprints 168, 174 and 178 and names `process/probes`, a folder that does not exist) and `scripts/run_tool_agent.py` (which cites a § mark) with one plain sentence each, saying what the script does. The property to check: each file's module docstring is one line, equal to the sentence below, and `tests/scripts/test_run_tool_agent.py` passes.

## prerequisites

- 073 (changes line 29 of `scripts/run_tool_agent.py`, `from substrate._support.kinds import RunStatus` to `from substrate.event import RunStatus`; the file stays 128 lines and lines 1–19 are as quoted in step 2)
- Deck order: after 180.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `scripts/probe_provider_rate_limit.py` (230 lines)
- `scripts/run_tool_agent.py` (128 lines after 073)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; the probe's default output path `process/probes/…` (line 82 before the card) is code and stays. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/probe_provider_rate_limit.py`
- `scripts/run_tool_agent.py`

### Steps

1. In `scripts/probe_provider_rate_limit.py`, replace lines 3–52.

   Old:

```python
"""Probe the actual behavior of a provider's rate-limit surface at rising concurrency.

Sprint 178 (closes external round-2 M4): the 2026-08-12 halt's reason (2) named a load-
bearing gap — "I read Ollama Cloud's '3 concurrent models' (Pro) as '3 concurrent requests
per model' and built the per-model semaphore against that misread invariant. The
actual documented cap is distinct-model count; per-request rate limits are not published
and I never checked the 429 response body or headers to learn what was actually being
denied." Twelve sprints later, Sprint 168 released the semaphore during sleep and
Sprint 174 added a 20% sustained-denial bound; both are sized against an unmeasured
invariant. Every future boundary defense (roadmap v2 S5.2 `RateLimitProducer`, S5.3
`ContainerProducer`, S5.4 `ImageProducer`) will inherit the same guess unless someone
measures.

This script hits the endpoint at rising concurrency and captures every response's
status_code, headers (especially Retry-After and any x-ratelimit-* keys), and the first
1000 bytes of the response body. Output goes to `process/probes/<timestamp>_probe.csv`
so subsequent analysis reads it back without re-hitting the tier. A CSV per (attempt_n,
model, status, wall_ms, retry_after, body_head) is the ground-truth artifact the roadmap
v2 producer sprints size their contracts against.

Usage
-----
    SUBSTRATE_PROBE_MODEL=deepseek-v4-pro:cloud \\
    SUBSTRATE_PROBE_N_MAX=10 \\
    SUBSTRATE_PROBE_DURATION_S=60 \\
    OLLAMA_HOST=https://ollama.com \\
    OLLAMA_API_KEY=... \\
    uv run python scripts/probe_provider_rate_limit.py

Env
---
    SUBSTRATE_PROBE_MODEL:      the model tag to hit (e.g. "deepseek-v4-pro:cloud")
    SUBSTRATE_PROBE_N_MAX:      max concurrent workers (default 10)
    SUBSTRATE_PROBE_DURATION_S: probe duration per concurrency level, seconds (default 30)
    SUBSTRATE_PROBE_N_STEPS:    comma-separated concurrency ladder (default "1,2,3,5,8,10")
    OLLAMA_HOST:                base URL (default "https://ollama.com")
    OLLAMA_API_KEY:             required for cloud endpoints
    SUBSTRATE_PROBE_OUT:        override output CSV path

What it does NOT do
-------------------
- Not a substrate topology (yet). Roadmap v2 S5.2's `RateLimitProducer` will run under a
  substrate topology and emit typed events; this probe is the ground-truth measurement
  the producer's contract sizes against. Keeping the probe outside substrate for now
  keeps it fast to iterate — a topology adds ceremony that the measurement does not need.
- Not a load test. The concurrency ladder is small (1..10) because the goal is
  measurement, not stress. A load test that saturates the tier is a different tool.
- Does not commit its output. The CSV lands under `process/probes/`; the caller decides
  what to publish in `docs/preregistrations/` alongside the roadmap v2 S5.2 card.
"""
```

   New:

```python
"""Measures a provider's rate limiting by calling it at rising concurrency and writing a CSV."""
```

   The file is then 181 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `scripts/run_tool_agent.py`, replace lines 3–19.

   Old:

```python
"""Run the tool-loop agent: a real local Ollama model driving substrate's tool loop.

The runnable entrypoint for `docs/tool-loop/tool-loop-agent.md`. Give it a task and a model; it runs
the `tool_loop` topology in walkthrough mode with the real tool suite, then prints what the model
did (the ToolCalls / ToolResults / FinalAnswer) and where the full replayable record landed.

Examples:
    cd substrate
    uv run python scripts/run_tool_agent.py \
        --task "Create a file at {workdir}/out.txt containing exactly: substrate works. Then
        answer."
    uv run python scripts/run_tool_agent.py --model llama3.2:1b --read-only \
        --task "List the .py files under {workdir} and tell me how many there are."

SAFETY: without --read-only the suite includes edit_file / write_file / bash, which mutate the host
and are UNGATED (see docs/tool-loop/tool-loop-agent.md §5). Point --workdir at a scratch directory.
"""
```

   New:

```python
"""Runs the tool-loop topology with a local Ollama model and prints what the model did."""
```

   The file is then 112 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p scripts/probe_provider_rate_limit.py` prints `"""Measures a provider's rate limiting by calling it at rising concurrency and writing a CSV."""`.
- `sed -n 3p scripts/run_tool_agent.py` prints `"""Runs the tool-loop topology with a local Ollama model and prints what the model did."""`.
- `test "$(wc -l < scripts/probe_provider_rate_limit.py)" -eq 181 && test "$(wc -l < scripts/run_tool_agent.py)" -eq 112` returns 0.
- `sh -c "! grep -qiE 'sprint|§' scripts/probe_provider_rate_limit.py scripts/run_tool_agent.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import ast; ast.parse(open('scripts/probe_provider_rate_limit.py').read())"` returns 0.
- `uv run --locked --extra dev --python 3.12 python scripts/run_tool_agent.py --help` returns 0.
- `head -1 scripts/probe_provider_rate_limit.py scripts/run_tool_agent.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check scripts/probe_provider_rate_limit.py scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/probe_provider_rate_limit.py scripts/run_tool_agent.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/scripts/test_run_tool_agent.py -q`

`tests/scripts/test_run_tool_agent.py` is the one test that imports either script. The probe has none and is not run: importing it requires `SUBSTRATE_PROBE_MODEL` and `OLLAMA_API_KEY` and it calls a live endpoint; the `ast.parse` assertion stands for it. No `mypy` command: `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `1 passed`, as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both scripts open, after the license header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Gap B of the review, entries 55 and 56 of the list in `DECK-chunk-1.md` (deck Settled 9).
- The old docstrings held run instructions and the probe's environment variables. The variables stay readable in the code (`_env(...)`, lines 73–84 before the card), and `run_tool_agent.py --help` prints its options.
- `run_tool_agent.py` mutates the host without `--read-only`; that warning went with the docstring. The `--read-only` option's help text (`inspect-only suite (no edit/write/bash)`) still states it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
