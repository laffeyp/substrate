# Sprint 155 — `spec_references/codesynth.py` meets the form

---
id: 155
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/spec_references/codesynth.py`, replace the docstring with one plain sentence and import `ViewName` from `substrate.view.definition`. The property to check: the module does not name `substrate._support`.

## prerequisites

- The `core` card (001–060) that defines `ViewName` in `src/substrate/view/definition.py`

## context_files

- `sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Placement of the rest of `_support/` (rule 7)", the row for `ViewName`
- `src/substrate/examples/spec_references/codesynth.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring and import lines change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/codesynth.py`, lines 3–29. Old:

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

- The same file, lines 47–48 as they stand before the edit above. Old:

```python
from substrate.view.definition import View
from substrate._support.names import ViewName
```

New:

```python
from substrate.view.definition import View, ViewName
```

### Content assertions

- `sh -c "! grep -q '_support' src/substrate/examples/spec_references/codesynth.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/codesynth.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/codesynth.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/spec_references/codesynth.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/codesynth.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "spec_references/codesynth.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references/test_reference_topologies.py` returns 0

## done criteria

The module opens with one plain sentence and imports `ViewName` from its home.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
