# Sprint 152 — `pair_coding.py` meets the form

---
id: 152
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/pair_coding.py`, replace the docstring with one plain sentence and import `ViewName` from `substrate.view.definition`. The property to check: the module does not name `substrate._support`.

## prerequisites

- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Placement of the rest of `_support/` (rule 7)", the row for `ViewName`
- `src/substrate/examples/pair_coding.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and import lines change; the example's committed run record does not.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/pair_coding.py`, lines 3–36. Old:

```python
"""Pair coding topology — driver + navigator, chunked instantiation (Sprint 131).

A driver Producer streams code one chunk at a time; a navigator Producer, fired on each of
the driver's CodeChunk emissions, reads a View of the accumulating code and emits a typed
Suggestion; a Route stages the Suggestion into a slot; a Trigger fires the driver's NEXT
chunk instantiation reading the staged suggestion. So the driver "learns" from the navigator
across instantiations — the kernel's route-context-into-a-future-instantiation pattern made
visible as a software ritual.

The honest constraint (kernel input immutability): a Route stages into the NEXT instantiation,
never into a running Producer, so the driver runs in chunked instantiations (one chunk each)
rather than a single continuous stream. That is chunked pair coding, not human live pair
coding — the walkthrough doc says so plainly.

Determinism note (DEVIATION from the sprint card, surfaced to BLACKBOARD): the card gates the
next chunk on a ChunkBoundary event. A driver emits its CodeChunk and ChunkBoundary back to
back, so gating on ChunkBoundary would race the navigator's Suggestion (the boundary often
lands before the suggestion is staged) — nondeterministic, which breaks Level-2 replay. We gate
the next chunk on the navigator's Suggestion instead: a REAL data dependency (chunk N+1 cannot
start until the navigator has reviewed chunk N), so the record is deterministic and the
"driver learns from navigator" claim is load-bearing rather than incidental. ChunkBoundary is
still emitted as a semantic unit-complete marker (and for the TUI), just not as the gate.

Stage 5 of the substrate refactor: `pair_coding_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
Names derive from the code or pin to the closed `_Vocab` enum where a name is
a contract on the record: the driver and navigator kinds derive from their body functions
(`driver`, `navigator`); the `to-navigator` Trigger derives as `navigator-on-code-chunk` and the
`next-chunk` Trigger as `driver-on-suggestion` (`<what-it-starts>-on-<event>`); the Route derives
as `suggestions-on-suggestion`. The accumulating-code View (`code`) and the Route slot the driver
reads from `staged` (`suggestions`) pin to `_Vocab`, since every reader names them. The events are
byte-identical to the pre-conversion builder's under a committed derived-name map (only the derived
Trigger/Route ids and `fingerprint.qualname` differ).
"""
```

New:

```python
"""A driver emits given code in chunks, and waits for a navigator's suggestion before the next."""
```

- The same file, lines 55–56 as they stand before the edit above. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `sh -c "! grep -qE '_support|Sprint 131' src/substrate/examples/pair_coding.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/pair_coding.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/pair_coding.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_pair_coding.py tests/examples/test_topology_replay.py` returns 0

## done criteria

The module opens with one plain sentence and imports `ViewName` from its home.

## notes

The driver emits the chunks it is given (`pair_coding.py:105`) and discards the model's reply (line 102), so the sentence does not say it writes code.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
