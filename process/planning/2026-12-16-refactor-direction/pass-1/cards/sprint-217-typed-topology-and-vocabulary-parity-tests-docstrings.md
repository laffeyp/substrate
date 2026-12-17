# Sprint 217 — the typed-topology and vocabulary-parity tests open with one plain sentence

```yaml
---
id: 217
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `76feb96b`. Cards 092 and 121 change `tests/kernel/test_typed_topology.py` (092 lines 32 and 35; 121 the `first_module` list and the script string, leaving 286 lines) and card 091 changes import lines of `tests/kernel/test_vocabulary_parity.py` (74 lines kept); none touches the docstrings quoted below.

## scope

Replace the module docstrings of `tests/kernel/test_typed_topology.py` (which cites sprint 365) and `tests/kernel/test_vocabulary_parity.py` (which cites sprint 394 and names `src/substrate/lifecycle.py` and `types.py`, which do not exist) with one plain sentence each, saying what the file tests. The property to check: each file's module docstring is one line, equal to the sentence below, and both files pass their thirteen tests.

## prerequisites

- 092 and 121 (`test_typed_topology.py` is 286 lines after 121; lines 3–13 are as quoted in step 1)
- 091 (`test_vocabulary_parity.py` stays 74 lines; lines 3–22 are as quoted in step 2)
- Deck order: after 216.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `tests/kernel/test_typed_topology.py` (286 lines after 121)
- `tests/kernel/test_vocabulary_parity.py` (74 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the two files above

### Invariants

- `process/signals/current.json` is not modified; `test_vocabulary_parity.py` reads it.
- Lines 1–2, the license header, are not changed in either file. Neither file has a NOTE comment.
- Only the docstring lines below change; no import, test, helper or script string changes. No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `tests/kernel/test_typed_topology.py`
- `tests/kernel/test_vocabulary_parity.py`

### Steps

1. In `tests/kernel/test_typed_topology.py`, replace lines 3–13.

   Old:

```python
"""Sprint 365 — the typed declaration pieces beside today's builder.

Proves the card's dual + observation contract:
- the four wiring mistakes are each rejected by ``mypy --strict`` (subprocess over the
  non-collected negatives module);
- one declaration runs twice and fires the judge both times (the declaration holds no run
  state: a fresh firing policy is minted per run);
- ``Topology`` / ``Fragment`` are frozen, carry the builder-form fields, derive every name, and
  the constructor refuses malformed declarations;
- the Route, Slot, external-kind, multi-kind and composition forms translate onto the builder.
"""
```

   New:

```python
"""Tests the typed Topology declaration: imports, mypy checks, frozen fields and Route forms."""
```

   The file is then 276 lines; the blank line and `from __future__ import annotations` follow unchanged.

2. In `tests/kernel/test_vocabulary_parity.py`, replace lines 3–22.

   Old:

```python
"""Sprint 394 — gate the locked lifecycle vocabulary against the code.

`process/signals/current.json` (the locked vocabulary, symlinked to `0.5.json`) documents the
twelve reserved `substrate.*` lifecycle kinds. Nothing checked that document against the code, and
the version pointer had already drifted (`kinds.VOCAB_VERSION` and its comments cited 0.3/0.4
while `current.json` points at 0.5). This test closes the loop for the TAG SET: the kinds the
vocabulary names and the kinds the kernel can actually emit must be the same twelve, or the build
fails.

The code's source of truth is the frozen msgspec Structs DEFINED in `src/substrate/lifecycle.py`
(one per lifecycle kind; `ProducerRef`, imported from `types.py`, is not one of them). The code set
is derived by importing the module and collecting those Structs programmatically — never a
hand-copied list, which would be a second place to drift. A wire kind is `substrate.` + the Struct's
class name (`kinds.RUN_STARTED == "substrate.RunStarted"` beside `class RunStarted`), so the
vocabulary's tag names minus the `substrate.` prefix must equal the Struct class names.

What the gate catches: a new kernel lifecycle Struct added without a vocabulary bump (code set gains
a name the vocabulary lacks), and a vocabulary tag with no backing Struct (vocabulary names a kind
the code cannot emit). Both fail, named by which side carries the extra.
"""
```

   New:

```python
"""Tests that the lifecycle kinds in the signal vocabulary match the lifecycle event Structs."""
```

   The file is then 55 lines; the blank line and `from __future__ import annotations` follow unchanged.

### Content assertions

- `sed -n 3p tests/kernel/test_typed_topology.py` prints `"""Tests the typed Topology declaration: imports, mypy checks, frozen fields and Route forms."""`.
- `sed -n 3p tests/kernel/test_vocabulary_parity.py` prints `"""Tests that the lifecycle kinds in the signal vocabulary match the lifecycle event Structs."""`.
- `test "$(wc -l < tests/kernel/test_typed_topology.py)" -eq 276 && test "$(wc -l < tests/kernel/test_vocabulary_parity.py)" -eq 55` returns 0.
- `sh -c "! grep -qiE 'sprint|types\.py|0\.5\.json|src/substrate/lifecycle' tests/kernel/test_typed_topology.py tests/kernel/test_vocabulary_parity.py"` returns 0.
- `head -1 tests/kernel/test_typed_topology.py tests/kernel/test_vocabulary_parity.py | grep -c SPDX` prints `2`.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check tests/kernel/test_typed_topology.py tests/kernel/test_vocabulary_parity.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/kernel/test_typed_topology.py tests/kernel/test_vocabulary_parity.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/kernel/test_typed_topology.py tests/kernel/test_vocabulary_parity.py -q`

No `mypy` command: both files are under `tests/`, and `mypy` checks `src/substrate` only.

## observation contract

- The pytest command reports `13 passed` (11 and 2): `test_typed_topology.py` collects 15 at `76feb96b` and 11 after card 121 halves the `first_module` cases.
- No record changes by design. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the license header, with one plain sentence saying what they test, and every command above returns 0.

## notes

- Gap B of the review, entries 127 and 128 of the list in `DECK-chunk-1.md`. The sentence says what the file tests when pass 1 ends (deck Settled 9).
- The assertion message in `test_vocabulary_lifecycle_tags_match_code_structs` reads `in code (lifecycle.py) but not in current.json` (line 67 at `76feb96b`, line 48 after this card). It is a test message, not the docstring, and is left; the fourth content assertion therefore searches for `src/substrate/lifecycle`, which only the old docstring holds.
- `W505` holds docstrings to 100 columns; both new lines are 96 columns.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
