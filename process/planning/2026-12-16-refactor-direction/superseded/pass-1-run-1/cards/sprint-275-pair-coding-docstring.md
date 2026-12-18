# Sprint 275 — the pair-coding example opens with one plain sentence

```yaml
---
id: 275
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes `src/substrate/examples/pair_coding.py`.

## scope

Replace the module docstring of `src/substrate/examples/pair_coding.py` (lines 3–36, which cite "Sprint 131", "the sprint card", "Stage 5 of the substrate refactor" and "design review r3") with one plain sentence saying what the file does. The property to check: the module docstring is one line, equal to the sentence below, and the three test modules that build the topology pass.

## prerequisites

- none

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/pair_coding.py` (181 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the file above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the license header, are not changed. The file has no NOTE comment.
- No line after the docstring changes. No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/pair_coding.py`

### Steps

1. Replace lines 3–36 (34 lines) with one line.

   Old (first and last lines of the block; every line from 3 to 36 goes, the "Determinism note" paragraph included):

```python
"""Pair coding topology — driver + navigator, chunked instantiation (Sprint 131).
...
Trigger/Route ids and `fingerprint.qualname` differ).
"""
```

   New:

```python
"""A driver writes code a chunk at a time, and a navigator's suggestion is routed into the next."""
```

   The file becomes 148 lines; line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/pair_coding.py` prints `"""A driver writes code a chunk at a time, and a navigator's suggestion is routed into the next."""`.
- `sed -n 5p src/substrate/examples/pair_coding.py` prints `from __future__ import annotations`.
- `test "$(wc -l < src/substrate/examples/pair_coding.py | tr -d ' ')" = 148` returns 0.
- `sh -c "! grep -niE 'sprint|stage 5|design review' src/substrate/examples/pair_coding.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/pair_coding.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_pair_coding.py tests/examples/test_topology_pressure.py tests/examples/test_topology_replay.py -q`

## observation contract

- No record changes by design. The record comparison runs at chunk close (checklist G).

## done criteria

The file opens, after the license header, with one plain sentence saying what it does, and every command above returns 0.

## notes

- The old "Determinism note" explains why the next chunk waits on the Suggestion and not on ChunkBoundary. It is history of a sprint card; the reason belongs in the commit message (DECK-chunk-1 Settled 9). The code at the next-chunk Trigger is unchanged.
- 99 columns, under `max-doc-length = 100`.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
