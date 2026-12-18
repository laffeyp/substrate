# Sprint 368 — one-sentence descriptions for `sidecar.py` and `projections/divergence.py`

```yaml
---
id: 368
status: pending
phase: 1
pass_kind: docs
---
```

Kind: fold (docstring). Written against substrate `fbddbee4` as cards 339–367 leave it.

## scope

Replace the module docstrings of `src/substrate/record/sidecar.py` (technical §3.8, §6.4, F-OBS-6, conformance check 14) and `src/substrate/record/projections/divergence.py` (decision D-8) with one plain sentence each. The property to check: each docstring is exactly the sentence below.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/record/sidecar.py` (122 lines)
- `src/substrate/record/projections/divergence.py` (252 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files below

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; the names `_D8_DROP_KEYS`, `_D8_NORMALIZE_KEYS` and `_d8_normalize_lifecycle` are private code and stay (deck Settled R5).

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/sidecar.py`
- `src/substrate/record/projections/divergence.py`

### Steps

1. In `src/substrate/record/sidecar.py`, replace lines 3–22.

   Old:

```python
"""Off-bus sidecars — diagnostics + writer stats (technical §3.8, §6.4; F-OBS-6).

The sidecars are NEVER on the bus: they are plain JSONL under `<root>/sidecar/`, keyed by
the `seq` they observed but NEVER sequence-numbered themselves, and the writer's append
cycle does NO sidecar I/O on the hot path. The load-bearing invariant (conformance
check 14, diagnostic invariance): **enabling a sidecar MUST leave the bus log
bit-identical.** This holds by construction here — the sidecar is a separate sink the
runtime feeds *after* a frame is appended (or between cycles), and when a sidecar is
disabled its feed methods are simply never called, so the cycle's bytes are identical
whether or not diagnostics/stats are on.

  - `diagnostics.jsonl` — non-firing predicate evaluations (result, elapsed, observed seq)
    and budget-violation observations (§3.8). Buffered in memory, flushed by a background
    cadence or at fsync boundaries; the cycle never blocks on it.
  - `writer_stats.jsonl` — operator metrics (cycles/sec, queue depths, …; §6.4), sampled
    periodically when `--writer-stats` is enabled.

Sidecar files are read-only-safe for any consumer (a dashboard, `substrate stats`, `tail`)
and are excluded from the record's frame/CRC/replay surface entirely.
"""
```

   New:

```python
"""The off-Bus sidecar files beside a run record: diagnostics and writer statistics."""
```

2. In `src/substrate/record/projections/divergence.py`, replace lines 3–5.

   Old:

```python
"""The D-8 comparators: `first_divergence` and `all_divergences`, and the normalization that decides
what two records of the same topology are compared on. Deterministic, read-only, and the results
cite sequence numbers."""
```

   New:

```python
"""Compares two run records and reports the first frame, or every field, where they differ."""
```

### Content assertions

- `grep -qxF '"""The off-Bus sidecar files beside a run record: diagnostics and writer statistics."""' src/substrate/record/sidecar.py` returns 0.
- `grep -qxF '"""Compares two run records and reports the first frame, or every field, where they differ."""' src/substrate/record/projections/divergence.py` returns 0.
- `sh -c "! grep -qE 'F-OBS-6|technical §|The D-8' src/substrate/record/sidecar.py src/substrate/record/projections/divergence.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/sidecar.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/sidecar.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/sidecar.py src/substrate/record/projections/divergence.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_sidecar.py tests/record/test_record_comparator.py tests/record/test_inspect.py -q`

## observation contract

- No record changes by design. Records, the full suite and project-wide gates run at chunk close (direction 25).

## done criteria

Both modules open with one plain sentence, and every command above returns 0.

## notes

- Inventory instances D12 (`sidecar.py`) and D13 (`divergence.py`). Deck chunk 1, Settled 9.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
