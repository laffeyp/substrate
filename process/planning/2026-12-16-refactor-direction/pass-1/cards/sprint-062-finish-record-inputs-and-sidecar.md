# Sprint 062 — finish `record/inputs.py` and `record/sidecar.py`

---
id: 062
status: pending
phase: 1
pass_kind: architecture
---

## scope

`src/substrate/record/inputs.py` imports `InputTypeError` from `exceptions.py`, and it and `src/substrate/record/sidecar.py` open with one sentence. The checkable property: neither file names `_support`, and both pass the form checks.

## prerequisites

- 004

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "Errors" and "Docstrings"
- `src/substrate/record/inputs.py`
- `src/substrate/record/sidecar.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- no line below the imports changes
- `exceptions.py` imports nothing from `record/`; no cycle

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/record/inputs.py`
- `src/substrate/record/sidecar.py`

### Edits

`src/substrate/record/inputs.py`, lines 3–16, old:

```python
"""Producer input check — the accepted input types (technical §8.3 / F-PROD-3, amended K267).

A Producer input is built from: None, str, bool, int, float; lists and tuples; sets and
frozensets; mappings with string keys; frozen msgspec Structs; content-hash BlobRefs. Anything
else (raw bytes, open handles, datetimes, arbitrary objects, mutable Structs) raises
InputTypeError naming the exact path. Execution resources belong in topology configuration,
closed over by Producer factories.

The check only validates. Isolation is the kernel's job: it records the input's canonical bytes
and hands the Producer a fresh decode of those same bytes (kernel/producer_input.py
`producer_input`), so the Producer runs with exactly what the record holds, as its own copy.
This replaced sealing (read-only MappingProxyType and tuples), which gave the Producer a second
form of every input and caused four bugs (sprints 049, 052, 053; K261).
"""
```

New:

```python
"""Checks the types of a Producer's input and names the path of the first one refused."""
```

`src/substrate/record/inputs.py`, lines 25–26 of the file before this card, old:

```python
from .._support.errors import InputTypeError
from ..event import BlobRef
```

New:

```python
from ..event import BlobRef
from ..exceptions import InputTypeError
```

`src/substrate/record/sidecar.py`, lines 3–22, old:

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
"""The sidecar files kept off the Bus in a run record's root: diagnostics and writer statistics."""
```

### Content assertions

- `sh -c '! grep -q "_support" src/substrate/record/inputs.py src/substrate/record/sidecar.py'` returns 0

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/record/inputs.py src/substrate/record/sidecar.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/record/inputs.py src/substrate/record/sidecar.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/record/inputs.py src/substrate/record/sidecar.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/record/inputs.py src/substrate/record/sidecar.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "record/inputs.py or record/sidecar.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/kernel/test_input_check.py tests/kernel/test_input_isolation.py tests/record/test_sidecar.py` returns 0

## observation contract

Not required: `pass_kind: architecture`, no behavior changes.

## done criteria

Both modules meet the form, and the checks return 0.

## notes

The `§` marks inside the messages of `InputTypeError` are strings the program raises, not docstrings; they stay.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] Signal contract names no tag outside the vocabulary.
- [x] Artifact contract is gradable.
- [x] Observation contract not required for this `pass_kind`.
- [x] At most two files, one concept.
