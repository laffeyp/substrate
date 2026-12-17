# Sprint 186 — `test_rate_limit.py` and `test_respond_seam.py` open with one plain sentence

```yaml
---
id: 186
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (a description replaces a history). Written against substrate `76feb96b`.

## scope

Replace the module docstring of `tests/agents/models/test_rate_limit.py` (lines 3–18, citing stage 6, cards 413 and 414 and sprint 168) and of `tests/agents/models/test_respond_seam.py` (lines 3–14, citing stage 6 and card 396) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: each docstring is one line and cites no sprint, stage, round, section mark, decision or amendment.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_rate_limit.py` (331 lines)
- `tests/agents/models/test_respond_seam.py` (109 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstrings change. Lines 1–2 (the SPDX license line and the copyright line) of each file stay word for word, and so does every line after the docstring.
- No test is removed, skipped or renamed.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_rate_limit.py`
- `tests/agents/models/test_respond_seam.py`

### Steps

1. In `tests/agents/models/test_rate_limit.py`, replace lines 3–18 with one line. Line 19 (blank) and line 20 (`from __future__ import annotations`) stay.

   Old (lines 3–18):

```python
"""Rate-limit shim spike (design DESIGN-2026-08-11-responder-rate-limit-shim.md),
pinned on the merged seam `respond_to` (stage 6, card 414).

The contract fold removes the `respond`/`arespond` seam these tests used to drive; the
wrapper's surviving model call is the async `respond_to(request) -> ModelResponse`, gated
IDENTICALLY to the old `arespond` — the same per-(provider, model) semaphore caps concurrency
and the same Retry-After / backoff loop honours 429/503, with the slot held only around each
in-flight call and released during the retry sleep (sprint 168 F1). The in-flight call is now
the inner responder's `respond_to`. Every assertion below moved onto `respond_to`: the gate is
per-key not per-wrapper, Retry-After is honoured on 429, exhaustion raises typed
ProviderRateLimited, the slot is released during retry-sleep, and distinct keys isolate.

No test exercised `arespond`'s sync-fallback (every double here defines the async seam), so
nothing was dropped in the migration — unlike card 413's ensemble, which had an explicit
fallback test with no `respond_to` analogue.
"""
```

   New (line 3):

```python
"""Tests RateLimitedResponder's per-key concurrency cap and its retries on 429 and 503."""
```

2. In `tests/agents/models/test_respond_seam.py`, replace lines 3–14 with one line. Line 15 (blank) and line 16 (`from __future__ import annotations`) stay.

   Old (lines 3–14):

```python
"""The one `respond(request)` seam on the wrappers and CommandLineResponder,
each byte-identical to the frozen metered path (stage 6, the fold — formerly the card-396
`respond_to` oracle). The guards:

  - `EnsembleResponder.respond` cycles the backends round-robin — one wrapped call per invocation —
    and forwards the chosen backend's `respond` result unchanged.
  - `RateLimitedResponder.respond` returns the inner responder's `ModelResponse` (the gate caps
    concurrency; it does not transform the answer).
  - `CommandLineResponder.respond`'s `ModelResponse.usage` is byte-identical to the frozen
    `call_responder_metered(cli, prompt, system=system)` reference — the CLI subprocess is a real
    deterministic `python3` echo, so no network or mock machinery is needed to pin the counts.
"""
```

   New (line 3):

```python
"""Tests respond on EnsembleResponder, RateLimitedResponder and CommandLineResponder."""
```

### Content assertions

- `grep -cF '"""Tests RateLimitedResponder'"'"'s per-key concurrency cap and its retries on 429 and 503."""' tests/agents/models/test_rate_limit.py` prints `1`.
- `grep -cF '"""Tests respond on EnsembleResponder, RateLimitedResponder and CommandLineResponder."""' tests/agents/models/test_respond_seam.py` prints `1`.
- For each of the two paths, `uv run --locked --extra dev --python 3.12 python -c "import ast, re, sys; d = ast.get_docstring(ast.parse(open(sys.argv[1]).read())); assert d and '\n' not in d and not re.search(r'sprint|stage [0-9]|§|round [0-9]|decision #|amendment|r[0-9]+:', d, re.I)" <path>` returns 0.
- For each of the two paths, `head -2 <path> | grep -c '^# '` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_rate_limit.py tests/agents/models/test_respond_seam.py -q`

## observation contract

- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after their two header lines, with the sentence given, and every command above returns 0.

## notes

- Gap-B list entries 65 and 66.
- Neither file holds a NOTE comment, and no card of 054–108 changes either file.
- The old docstring of `test_rate_limit.py` names `respond_to`; the code it tests calls `respond`, and so does the new sentence.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
