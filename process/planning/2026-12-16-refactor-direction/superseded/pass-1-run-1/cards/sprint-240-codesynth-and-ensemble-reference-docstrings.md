# Sprint 240 — the code-synthesis and ensemble reference topologies each open with one plain sentence

```yaml
---
id: 240
status: pending
phase: 1
pass_kind: docs
---
```

Kind: docstring. Written against substrate `fbddbee4`. No card before this one changes either file.

## scope

Replace the module docstrings of `src/substrate/examples/spec_references/codesynth.py` (27 lines citing "product §8" and "stage 5 of the substrate refactor") and `src/substrate/examples/spec_references/ensemble.py` (24 lines citing "product §8" and "stage 5 of the substrate refactor") with one plain sentence each. The property to check: each module docstring is one line, equal to the sentence below, and the reference-topology tests pass.

## prerequisites

- none. Deck order: after 239. Card 238 imports from both files and changes neither.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/codesynth.py` (196 lines)
- `src/substrate/examples/spec_references/ensemble.py` (130 lines)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2 of each file, the licence header, are not changed. Neither file has a NOTE comment.
- No file other than the two named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/codesynth.py`
- `src/substrate/examples/spec_references/ensemble.py`

### Steps

1. In `codesynth.py`, replace lines 3–29.

   Old:

```python
"""R-3 — Code synthesis with overlap, composed (product §8), as frozen ``Topology`` declarations.

A writer Producer streams code in chunks; a checker Producer (the "AST" stand-in) emits a
declaration event from a View on the writer's accumulating buffer when a complete declaration
appears (the chunk-boundary/overlap predicate); a typecheck Producer fires on each complete
declaration WHILE the writer is still streaming. The whole inner pipeline is wrapped as an EMBEDDED
SUBSTRATE that exports only ``ArtifactReady`` onto an OUTER two-stage topology.

Exercises: buffer Views (the checker predicate reads a View over the writer's emitted chunks),
chunk-boundary predicates with overlap (a declaration may span chunks; the predicate fires once per
COMPLETE declaration, not per chunk), composition / export maps (only ArtifactReady crosses the
inner→outer boundary), and ``substrate tail`` (the outer run is followable).

This is a deterministic STAND-IN, not a real toolchain: the "AST" detector is a ``def``-block
splitter over the buffered chunks (no tree-sitter dependency in CI), and the typecheck stage runs a
real but cheap, deterministic ``ast.parse()`` over the accumulated source — emitting ``ok=False`` on
a SyntaxError — so it genuinely checks something while staying reproducible. Swap a real
type/test checker into the typecheck Producer in your own topology; the wiring (a checker firing per
complete declaration as the writer streams) is what R-3 demonstrates.

Converted from the builder-function form at stage 5 of the substrate refactor. The events equal the
pre-conversion builder's under the Golden Master comparator with a derived-name map (only derived
names and ``fingerprint.qualname`` differ). No part is named by an author string: the inner
Producers derive their kinds from their bodies (``write``, ``ast``, ``typecheck``, ``artifact``),
the buffer View is ``buffer-write`` (its Producer), and the outer embedded Producer's kind is pinned
by a closed enum because it is a contract on the composed record.
"""
```

   New:

```python
"""Reference topology for code synthesis: a checker fires per declaration as the code streams."""
```

   The file becomes 170 lines; line 4 is blank and line 5 is `from __future__ import annotations`.

2. In `ensemble.py`, replace lines 3–26.

   Old:

```python
"""R-1 — Ensemble + adjudicator (product §8), as a frozen typed ``Topology`` declaration.

N candidate Producers stream answers to one question; a Bus-view Predicate ("≥ K candidates")
fires a single adjudicator (Once); on the adjudicator's completion, cancel-all-others cancels the
still-running candidates; all-completed finalises.

The cancellation facet is demonstrated on R-1's OWN record: ``slow_members`` linger
``linger_seconds`` before yielding, so a quorum of fast members fires the adjudicator while the
lingerers still sleep, and ``substrate.ProducerCancelled`` lands for each lingerer.

Exercises: concurrency (N candidates at once), Bus-view Predicates (the "≥K answers" gate reads a
``kind_buffer`` View over the bus), the Once firing policy, TerminationPolicy (cancel-others +
all-completed), and Level 3(a) replay with seeds.

Converted from the builder-function form at stage 5 of the substrate refactor. The wiring is
unchanged; the events equal the pre-conversion builder's under the Golden Master comparator with a
derived-name map (the only differences are the derived names and ``fingerprint.qualname``). No
Producer, View or Trigger here is named by an author string: each member's kind is ``answer-<name>``
(its body ``answer`` plus its ``key``), the adjudicator's is ``adjudicate`` (its body), the View is
``kind-buffer-candidate`` (its kind) and the Trigger is ``adjudicate-on-candidate``.

Dual-mode: a DeterministicResponder (CI — proves the wiring; every kind flagged deterministic) or a
real local LLM per member (walkthrough — proves the adjudication claim).
"""
```

   New:

```python
"""Reference topology for an ensemble: candidates answer at once and one adjudicator picks one."""
```

   The file becomes 107 lines; line 4 is blank and line 5 is `from __future__ import annotations`.

### Content assertions

- `sed -n 3p src/substrate/examples/spec_references/codesynth.py` prints `"""Reference topology for code synthesis: a checker fires per declaration as the code streams."""`.
- `test "$(wc -l < src/substrate/examples/spec_references/codesynth.py | tr -d ' ')" = 170` returns 0.
- `sed -n 3p src/substrate/examples/spec_references/ensemble.py` prints `"""Reference topology for an ensemble: candidates answer at once and one adjudicator picks one."""`.
- `test "$(wc -l < src/substrate/examples/spec_references/ensemble.py | tr -d ' ')" = 107` returns 0.
- `sed -n 5p src/substrate/examples/spec_references/codesynth.py` and `sed -n 5p src/substrate/examples/spec_references/ensemble.py` each print `from __future__ import annotations`.
- `sh -c "! grep -qiE '§|stage 5' src/substrate/examples/spec_references/codesynth.py src/substrate/examples/spec_references/ensemble.py"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/codesynth.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/codesynth.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/codesynth.py src/substrate/examples/spec_references/ensemble.py`
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references -q`

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`.
- No record changes by design: a module docstring is in no record. The full suite and the project-wide gates run at chunk close (checklist G), not by this card (direction 25).

## done criteria

Both files open, after the licence header, with one plain sentence saying what they do, and every command above returns 0.

## notes

- Plan, pass 1, "Docstrings"; deck-chunk-1 Settled 9.
- `tests/examples/test_real_model_demos.py` also imports both files; its tests are marked `realmodel` and need Ollama, so the card does not run them; the import is checked by the pytest command above through `test_reference_topologies.py`.
- `W505` holds docstrings to 100 columns; the new lines are 97 and 98.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: docs`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 2 files, one concept.
