# Sprint 226 — the sidecar and topology-manifest tests open with one plain sentence

```yaml
---
id: 226
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Card 104 changes import lines of `tests/record/test_sidecar.py` (101 lines kept) and card 105 import lines of `tests/record/test_topology_manifest.py` (138 lines kept); neither touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/record/test_sidecar.py` (which cites technical §3.8, §6.4, conformance check 14 and D-8) and `tests/record/test_topology_manifest.py` (which cites sprint 461 and stage 10) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their 22 tests.

## prerequisites

- 104 (`test_sidecar.py` stays 101 lines; lines 3–9 are as quoted in step 1)
- 105 (`test_topology_manifest.py` stays 138 lines; lines 3–11 are as quoted in step 2)
- Deck order: after 225.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/record/test_sidecar.py` (101 lines)
- `tests/record/test_topology_manifest.py` (138 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` and `process/signals/proposals.json` are not modified; `test_topology_manifest.py` reads both.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test or helper changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/record/test_sidecar.py`
- `tests/record/test_topology_manifest.py`

### Steps

1. In `tests/record/test_sidecar.py`, replace lines 3–9.

   Old:

```python
"""Off-bus sidecar tests (technical §3.8, §6.4; conformance check 14).

The load-bearing property is DIAGNOSTIC INVARIANCE (check 14): enabling the diagnostic
sidecar (or writer-stats) leaves the bus log bit-identical. Wall-clock `t` is the only
per-run-varying envelope field (excluded from D-8); the bit-identity comparison is over
every frame with `t` normalized out — kind, seq, schema, producer, payload, crc-modulo-t
must be identical whether diagnostics are on or off."""
```

   New:

```python
"""Tests that diagnostic and writer-stats sidecars leave the run record unchanged."""
```

   The file is then 95 lines; the blank line and `from enum import StrEnum` follow unchanged.

2. In `tests/record/test_topology_manifest.py`, replace lines 3–11.

   Old:

```python
"""Sprint 461 (stage 10, B1): one `TopologyManifest` Struct for writer and reader, with the
`initial_producers` field (vocabulary v0.7, `P-MANIFEST-INITIAL-PRODUCERS`).

The checks: the Struct `Runtime` writes is the one `Record.topology()` decodes (round-trips every
committed record exactly); `initial_producers` equals `Topology.initial`'s kinds and the kinds of
the record's own `__initial__` firings; `topology_graph`'s `is_initial` equals what the old
inference from those firings gave; the vocabulary is v0.7 with the ratified proposal while the
emitted stamp stays 0.4; a record written before v0.7 decodes with the field empty.
"""
```

   New:

```python
"""Tests the `TopologyManifest` a run writes and its `initial_producers` field."""
```

   The file is then 130 lines; the blank line and `import json` follow unchanged.

### Content assertions

- `sed -n 3p tests/record/test_sidecar.py` prints `"""Tests that diagnostic and writer-stats sidecars leave the run record unchanged."""`.
- `sed -n 3p tests/record/test_topology_manifest.py` prints `"""Tests the `TopologyManifest` a run writes and its `initial_producers` field."""`.
- `test "$(wc -l < tests/record/test_sidecar.py)" -eq 95 && test "$(wc -l < tests/record/test_topology_manifest.py)" -eq 130` returns 0.
- `sh -c "! grep -qiE 'sprint|§|stage 10|D-8|check 14' tests/record/test_sidecar.py tests/record/test_topology_manifest.py"` returns 0.
- `head -1 tests/record/test_sidecar.py tests/record/test_topology_manifest.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/record/test_sidecar.py tests/record/test_topology_manifest.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/record/test_sidecar.py tests/record/test_topology_manifest.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/record/test_sidecar.py tests/record/test_topology_manifest.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `22 passed` (4 and 18), as at `76feb96b`.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 145 and 146 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9). The old `test_topology_manifest.py` docstring also named vocabulary v0.7 and stamp 0.4, which the file's last test contradicts (it checks 0.8); both go.
- `W505` holds docstrings to 100 columns; both new lines are within it.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
