# Sprint 634 — `test_topology_pressure.py` and `test_topology_replay.py` open with one plain sentence

```yaml
---
id: 634
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4` as cards 519 and 520 leave the two files. Card 519 changes line 23 of `test_topology_pressure.py` and card 520 changes line 15 of `test_topology_replay.py`. Each of those lines is one import, and neither card changes a file's length. This card quotes only the docstring lines 3–11 and 3–9, which neither card touches.

## scope

Replace the module docstrings of `tests/examples/test_topology_pressure.py` (lines 3–11, which cite "D-8 log-equivalent") and `tests/examples/test_topology_replay.py` (lines 3–9, which cite "Phase-2", "S-11", "D-5" and "A1.1") with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is the one line below, and both pass.

## prerequisites

- 519 (line 23 of `test_topology_pressure.py`)
- 520 (line 15 of `test_topology_replay.py`)

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_topology_pressure.py` (229 lines)
- `tests/examples/test_topology_replay.py` (61 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the docstring lines change; no test is removed or skipped.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_topology_pressure.py`
- `tests/examples/test_topology_replay.py`

### Steps

1. In `tests/examples/test_topology_pressure.py`, replace lines 3–11.

   Old:

```python
"""Pressure + end-to-end tests for the CI configurations of the examples.

Beyond the happy-path structural tests, this exercises: the CLI end-to-end over the committed
records (CliRunner, real exit codes); determinism (two independent runs are D-8 log-equivalent
via first_divergence); LIVENESS (a topology finalises under reviewer FAILURES even when the
quorum is unreachable — all_completed finalises on every Producer ending, see the corrected
per-test note); and the negative paths (a failing model, boundary quorums, single / deep /
high-fanout shapes, runaway recursion at the shallowest depth).
"""
```

   New:

```python
"""Tests the CI configurations end to end: the CLI, determinism, failures and edge shapes."""
```

   Line 4 stays blank and line 5 is then `from __future__ import annotations`. The file is then 221 lines.

2. In `tests/examples/test_topology_replay.py`, replace lines 3–9.

   Old:

```python
"""Level-2 replay verification for the bundled Phase-2 topologies (S-11 tail).

Each topology's CI-mode record replays at Level 2 — every substrate.TriggerFired's recorded
resolved input re-hashes to its recorded input_sha256 (D-5). Level 3(b) byte-identity is the
deferred A1.1 item (replay(level="3b") raises NotImplementedError, conformance check 6); these
topologies ship the same tier the runtime ships: Level 1/2 + 3(a) precondition.
"""
```

   New:

```python
"""Tests that each bundled topology's run record replays at Level 2 and refuses Level 3(b)."""
```

   Line 4 stays blank and line 5 is then `import pytest`. The file is then 55 lines.

### Content assertions

- `sed -n 3p tests/examples/test_topology_pressure.py` prints `"""Tests the CI configurations end to end: the CLI, determinism, failures and edge shapes."""`.
- `sed -n 3p tests/examples/test_topology_replay.py` prints `"""Tests that each bundled topology's run record replays at Level 2 and refuses Level 3(b)."""`.
- `test "$(wc -l < tests/examples/test_topology_pressure.py | tr -d ' ')" = 221 && test "$(wc -l < tests/examples/test_topology_replay.py | tr -d ' ')" = 55` returns 0.
- `sh -c "! grep -qE 'D-8|D-5|Phase-2|S-11|A1\.1' tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py -q`

No `mypy` command: the files are under `tests/`.

## observation contract

- The pytest command passes as after cards 519 and 520.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file's docstring is the one sentence above, and every command above returns 0.

## notes

- Inventory: `DECK-chunk-2-remaining.md`, group 4, rows G4-11 and G4-12. "D-8" and "D-5" are product-spec decision ids; the gap-B search of `DECK-chunk-1.md` asked for "decision #N" and missed them.
- Old paragraphs go (chunk 1 Settled 9). Each sentence is under 100 columns (`W505`).

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
