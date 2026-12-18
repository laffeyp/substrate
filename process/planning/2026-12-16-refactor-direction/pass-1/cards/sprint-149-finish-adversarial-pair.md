# Sprint 149 — `adversarial_pair.py` meets the form

---
id: 149
status: pending
phase: 1
pass_kind: architecture
---

## scope

In `src/substrate/examples/adversarial_pair.py`, replace the docstring with one plain sentence and move the two imports inside `adversarial_pair_topology` to the top of the module. The property to check: ruff reports no `PLC0415` in the module.

## prerequisites

- none

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Tooling, as installed", the `PLC0415` list
- `src/substrate/examples/adversarial_pair.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- Neither `models.deterministic_responder` nor `models.ollama.responder` imports `substrate.examples`, so no cycle forms.
- The example's committed run record does not change.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/adversarial_pair.py`, lines 3–24. Old:

```python
"""Adversarial pair topology — writer vs vulnerability-finder, bounded refinement (Wave 13).

A writer Producer emits an artifact; a vulnerability-finder Producer (fired on each artifact)
emits a typed Challenge; a Route stages the challenge into the writer's NEXT instantiation, which
revises to address it — a refinement loop bounded by an attempt-count predicate. The adversarial
pressure (find the weakness, then fix it) is INSTRUMENTED by the finder + the bounded loop, not
prescribed in a prompt. The precursor's GAN / red-team shape; in substrate it is the pair_coding
route-into-next-instantiation pattern with an adversarial second role and a bounded loop.

CI: deterministic stand-ins (the wiring runs reproducibly, Level-2 replayable). Walkthrough: a
real writer model and a real finder model.

Stage 5 of the substrate refactor: `adversarial_pair_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
No author string names a part: the writer/finder kinds derive from their bodies
(`write`, `find`); the two Triggers derive as `find-on-artifact` and `write-on-challenge`; the
artifacts View derives as `kind-buffer-artifact`; the challenge Route derives as
`challenge-on-challenge`. The one name that IS a contract — the staged slot the writer reads — pins
to the closed `_Vocab` enum (`challenge`). The events are byte-identical to the pre-conversion
builder's under a committed derived-name map (only the derived names and `fingerprint.qualname`
differ).
"""
```

New:

```python
"""A writer revises an artifact after each flaw a finder names, for a set number of attempts."""
```

- The same file, lines 35–37 as they stand before the edit above. Old:

```python
from substrate.termination.policy import quiescence
from substrate.models.model_call import Responder, ModelRequest
from substrate.trigger.context import Ctx
```

New:

```python
from substrate.termination.policy import quiescence
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder, ModelRequest
from substrate.models.ollama.responder import OllamaResponder
from substrate.trigger.context import Ctx
```

- The same file, lines 112–117 as they stand before the edits above. Old:

```python
) -> Topology:

    from substrate.models.deterministic_responder import DeterministicResponder
    from substrate.models.ollama.responder import OllamaResponder

    if walkthrough:
```

New:

```python
) -> Topology:

    if walkthrough:
```

### Content assertions

- `sh -c "! grep -qE '^ +from ' src/substrate/examples/adversarial_pair.py"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/adversarial_pair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/adversarial_pair.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/adversarial_pair.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/adversarial_pair.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "examples/adversarial_pair.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/test_adversarial_pair.py` returns 0

## done criteria

The module opens with one plain sentence and all its imports are at the top.

## notes

None.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
