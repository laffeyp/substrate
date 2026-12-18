# Sprint 205 — `tests/examples/test_game_of_life_declared.py` and `tests/examples/test_golden_master.py` open with one plain sentence

```yaml
---
id: 205
status: pending
phase: 1
pass_kind: docs
---
```

Kind: describe (module docstring only). Written against substrate `76feb96b`. No card of 054–108 changes either file.

## scope

Replace the module docstring of `tests/examples/test_game_of_life_declared.py` (lines 3–7) and of `tests/examples/test_golden_master.py` (lines 3–17) with one plain sentence each, saying what the file tests (PEP 257; deck Settled 9). The property to check: line 3 of each file is exactly the new one-line docstring, the license header on lines 1–2 is unchanged, and both files still collect and pass the same tests.

## prerequisites

- none. Deck order: this card runs after 204.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/examples/test_game_of_life_declared.py` (19 lines)
- `tests/examples/test_golden_master.py` (91 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified.
- Only the module docstring changes in each file; lines 1–2 (the license header) and every line after the docstring stay as they are.
- No test is removed, skipped or renamed: `test_game_of_life_declared.py` keeps its one test function and `test_golden_master.py` its two (one parametrized over ten examples).
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/examples/test_game_of_life_declared.py`
- `tests/examples/test_golden_master.py`

### Steps

1. In `tests/examples/test_game_of_life_declared.py`, replace lines 3–7 with one line.

   Old lines 3–7:

```python
"""Sprint 377 — the Game of Life engine is a frozen ``Topology`` declaration.

The record-level guard for `game_of_life` and `game_of_life_glider` is the golden master
(`test_golden_master_18_360`).
"""
```

   New line 3:

```python
"""Tests that the Game of Life topology is a Topology with world and cell Producers."""
```

2. In `tests/examples/test_golden_master.py`, replace lines 3–17 with one line.

   Old lines 3–17:

```python
"""Sprint 360 — the Golden Master over the committed CI-mode records of the examples.

A fresh `ci_mode` run is `first_divergence`-equivalent to the record committed under its
`examples/<name>/records/ci_mode.record/`. The committed records are the master; a change to an
example's frames fails this test until `uv run python scripts/gen_topology_records.py`
regenerates and re-commits that record.

The list is DRAWN FROM DISK, not hand-typed, so a dropped example is caught two ways: the count
assertion (exactly ten) and the directory-vs-factory cross-check (every record directory has a
CI configuration and vice versa). `tool_loop` keeps its record under `examples/` too, and is
checked by the agent library's own golden master.

Equivalence is 359's comparator with an empty name map; the card's invariant that it agrees with
`first_divergence` is asserted alongside every comparison.
"""
```

   New line 3:

```python
"""Tests that a fresh CI-mode run of each example matches the run record committed beside it."""
```

After the steps, `test_game_of_life_declared.py` has 15 lines and `test_golden_master.py` 77.

### Content assertions

- `grep -cxF '"""Tests that the Game of Life topology is a Topology with world and cell Producers."""' tests/examples/test_game_of_life_declared.py` prints `1`.
- `grep -cxF '"""Tests that a fresh CI-mode run of each example matches the run record committed beside it."""' tests/examples/test_golden_master.py` prints `1`.
- `sed -n 5p tests/examples/test_game_of_life_declared.py` prints `from __future__ import annotations`.
- `sed -n 5p tests/examples/test_golden_master.py` prints `from __future__ import annotations`.
- `grep -c '^# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0$' tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py` prints `1` for each file.
- `sh -c "! grep -nE 'Sprint|359|gen_topology_records' tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py"` returns 0.
- `grep -cE '^(async )?def test_' tests/examples/test_game_of_life_declared.py` prints `1`.
- `grep -cE '^(async )?def test_' tests/examples/test_golden_master.py` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/test_game_of_life_declared.py tests/examples/test_golden_master.py -q`

No `mypy` command: both changed files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command above reports `12 passed` (run at `76feb96b`): one in `test_game_of_life_declared.py`, and in `test_golden_master.py` the count test plus ten parametrized cases.
- No record changes by design. The run records, the full suite and the project-wide gates are compared and run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Each file opens, after its license header, with the one-sentence docstring above, the two files pass their twelve tests, and every command above returns 0.

## notes

- Gap-B entries 103 and 104: both cite "sprint 3" (from "Sprint 377" and "Sprint 360").
- The old `test_golden_master.py` docstring named `scripts/gen_topology_records.py` as the regeneration command; the pattern in the content assertion checks that the name leaves with the docstring. The test messages on old lines 60–91 are not touched.
- Neither file holds a NOTE comment.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
