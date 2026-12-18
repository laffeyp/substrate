# Sprint 338 — finish `scripts/probe_provider_rate_limit.py`

---
id: 338
status: pending
phase: 1
pass_kind: architecture
---

## scope

`scripts/probe_provider_rate_limit.py` opens with one sentence saying what it measures, with its usage and environment variables below and no sprint, round or roadmap number.

## prerequisites

- none

## context_files

- `scripts/probe_provider_rate_limit.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- `scripts/probe_provider_rate_limit.py`

### Invariants

- No line below the docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `scripts/probe_provider_rate_limit.py`

### Edits

Lines 3–52, old:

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
"""Measures how a provider limits its rate by calling it at rising concurrency and writing a CSV.

Usage, with the settings below in the environment:
    uv run python scripts/probe_provider_rate_limit.py

SUBSTRATE_PROBE_MODEL       the model to call, such as deepseek-v4-pro:cloud (required)
OLLAMA_API_KEY              the key sent with each call (required)
OLLAMA_HOST                 the base URL (default https://ollama.com)
SUBSTRATE_PROBE_N_STEPS     the numbers of concurrent workers to try (default 1,2,3,5,8,10)
SUBSTRATE_PROBE_N_MAX       steps above this number are skipped (default 10)
SUBSTRATE_PROBE_DURATION_S  seconds spent at each step (default 30)
SUBSTRATE_PROBE_OUT         the CSV to write
                            (default process/probes/<unix time>_probe_<model>.csv)

The CSV has one row per call: its status code, its time, the Retry-After and x-ratelimit headers,
and the first 1000 characters of the body.
"""
```

### Content assertions

- `grep -qxF '"""Measures how a provider limits its rate by calling it at rising concurrency and writing a CSV.' scripts/probe_provider_rate_limit.py` returns 0
- `grep -qxF '    uv run python scripts/probe_provider_rate_limit.py' scripts/probe_provider_rate_limit.py` returns 0
- `sh -c '! grep -qiE "sprint|roadmap" scripts/probe_provider_rate_limit.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/probe_provider_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/probe_provider_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml scripts/probe_provider_rate_limit.py` returns 0
- `uv run --locked --extra dev --python 3.12 python -m py_compile scripts/probe_provider_rate_limit.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

The script opens with its sentence and compiles.

## notes

No test covers the script; a run needs an API key. The environment variables and their defaults are read in lines 73–84 of the file before this card. The code requires `OLLAMA_API_KEY` for every host, where the old text said only for cloud endpoints.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
