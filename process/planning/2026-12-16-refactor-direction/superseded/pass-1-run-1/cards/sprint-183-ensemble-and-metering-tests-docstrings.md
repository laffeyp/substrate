# Sprint 183 — the ensemble and metering tests open with one plain sentence

```yaml
---
id: 183
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 095 changes line 28 of `tests/agents/models/test_metering.py` and leaves its docstring as quoted below; no card before this one changes `tests/agents/models/test_ensemble.py`.

## scope

Replace the module docstrings of `tests/agents/models/test_ensemble.py` (which cites sprint 157b, stage 6 and card 413) and `tests/agents/models/test_metering.py` (which cites sprint 1) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their thirteen tests.

## prerequisites

- 095 (changes line 28 of `test_metering.py`, `from substrate.producer.definition import Producer` to `from substrate.producer import Producer`; the file stays 119 lines and lines 1–18 are as quoted in step 2)
- Deck order: after 182.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/agents/models/test_ensemble.py` (128 lines)
- `tests/agents/models/test_metering.py` (119 lines after 095)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/agents/models/test_ensemble.py`
- `tests/agents/models/test_metering.py`

### Steps

1. In `tests/agents/models/test_ensemble.py`, replace lines 3–14.

   Old:

```python
"""EnsembleResponder — sprint 157b, pinned on the merged seam `respond_to` (stage 6, card 413).

The ensemble's four old seam methods (the sync and async, plain and metered call paths) are
removed by the contract fold; its one surviving model call is the async
`respond_to(request) -> ModelResponse`, which routes each successive call to the next backend
round-robin and forwards that backend's own `ModelResponse` UNCHANGED — "an ensemble adds routing,
not accounting". These tests exercise `respond_to` for: round-robin cycling across N backends (the
per-backend call record holds), provider-truth usage forwarded intact (`estimated=False`, the
backend's own model id), the word-count stand-in a plain backend derives in its own `respond_to`
(`estimated=True`, the backend's own id — NOT the "ensemble-standin" the removed metered path
synthesised), the degenerate single-backend case, and the empty-list rejection.
"""
```

   New:

```python
"""Tests that the ensemble responder routes calls round-robin and forwards each usage."""
```

   The file is then 117 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/agents/models/test_metering.py`, replace lines 3–18.

   Old:

```python
"""ModelUsage at the Responder seam — Sprint 1 of the objective-validation layer.

The matched-compute comparison the benchmarking layer rests on needs per-model-call token/latency
data, and the seam used to discard it (`OllamaResponder._content` kept only `message.content`).
These tests cover the seam in three regimes, all WITHOUT a network:

  - the deterministic stand-in derives stable usage (so a CI record stays byte-identical), verified
    end-to-end by emitting a ModelUsage event from a Producer and reading it back off the record;
  - the Ollama accounting parser reads prompt_eval_count / eval_count / total_duration off a literal
    /api/chat response dict (no daemon needed — the parse is a pure static method);
  - two runs of the metered topology are byte-identical (the derived usage did not break
    determinism).

The real-provider path (OllamaResponder.respond against a live daemon) is exercised in the
gated @realmodel walkthroughs, not here — the same dual-mode boundary every topology uses.
"""
```

   New:

```python
"""Tests the model usage the deterministic and Ollama responders report, and its record."""
```

   The file is then 104 lines; the blank line and `from msgspec import Struct` follow unchanged.

### Content assertions

- `sed -n 3p tests/agents/models/test_ensemble.py` prints `"""Tests that the ensemble responder routes calls round-robin and forwards each usage."""`.
- `sed -n 3p tests/agents/models/test_metering.py` prints `"""Tests the model usage the deterministic and Ollama responders report, and its record."""`.
- `test "$(wc -l < tests/agents/models/test_ensemble.py)" -eq 117 && test "$(wc -l < tests/agents/models/test_metering.py)" -eq 104` returns 0.
- `sh -c "! grep -qiE 'sprint|stage 6|card 413' tests/agents/models/test_ensemble.py tests/agents/models/test_metering.py"` returns 0.
- `grep -c '^from substrate.producer import Producer$' tests/agents/models/test_metering.py` prints `1` (card 095's line, unchanged).
- `head -1 tests/agents/models/test_ensemble.py tests/agents/models/test_metering.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/agents/models/test_ensemble.py tests/agents/models/test_metering.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/agents/models/test_ensemble.py tests/agents/models/test_metering.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/agents/models/test_ensemble.py tests/agents/models/test_metering.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `13 passed` (7 and 6), as at `76feb96b`. No network or model is used.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 59 and 60 of the list in `DECK-chunk-1.md` (deck Settled 9). The old ensemble text named `respond_to`; the method the tests call is `respond`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
