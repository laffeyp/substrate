# Sprint 156 — `spec_references/ensemble.py` opens with one plain sentence

---
id: 156
status: pending
phase: 1
pass_kind: architecture
---

## scope

Replace the module docstring of `src/substrate/examples/spec_references/ensemble.py`, which cites a spec section and a refactor stage, with one plain sentence. The property to check: the structure test passes on the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `src/substrate/examples/spec_references/ensemble.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Only the docstring changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/ensemble.py`, lines 3–26. Old:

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
"""Reference topology for an ensemble: members answer at once and an adjudicator picks one."""
```

### Content assertions

- `sh -c "! grep -qE '§|stage 5' src/substrate/examples/spec_references/ensemble.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/spec_references/ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/ensemble.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "spec_references/ensemble.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references/test_reference_topologies.py` returns 0

## done criteria

The module opens with one plain sentence and its tests pass.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
