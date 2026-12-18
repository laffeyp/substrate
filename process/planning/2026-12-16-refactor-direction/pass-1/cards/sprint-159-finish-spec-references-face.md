# Sprint 159 — `spec_references/__init__.py` states its names

---
id: 159
status: pending
phase: 1
pass_kind: architecture
---

## scope

Give the header-only `src/substrate/examples/spec_references/__init__.py` a docstring, the imports of the public names of its three topology modules, and an `__all__`. The property to check: every name in `__all__` imports from the package, and importing the package does not load `walkthrough.py`.

## prerequisites

- 155, 156, 157 (finish the three modules imported here)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, section "Package faces (rule 5)"
- `src/substrate/examples/spec_references/__init__.py`
- `src/substrate/examples/spec_references/codesynth.py`
- `src/substrate/examples/spec_references/ensemble.py`
- `src/substrate/examples/spec_references/pipeline.py`
- `src/substrate/examples/spec_references/walkthrough.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the context files

### Invariants

- The package does not import `walkthrough.py`: that module loads `models.ollama.responder`, which none of the three topology modules needs, and it is run with `python -m`.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/__init__.py`, lines 1–2, the whole file. Old:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Exports the three reference topologies: ensemble, pipeline and code synthesis."""

from substrate.examples.spec_references.codesynth import (
    ArtifactReady,
    CodeChunk,
    Declaration,
    OuterArtifact,
    TypecheckOk,
    codesynth_composed_topology,
    codesynth_inner_topology,
)
from substrate.examples.spec_references.ensemble import (
    Adjudicate,
    Candidate,
    Verdict,
    ensemble_topology,
    make_adjudicator,
    member,
)
from substrate.examples.spec_references.pipeline import (
    MAX_RETRIES,
    BadEmission,
    FailureReason,
    OperatorOverride,
    Recovered,
    RetryExhausted,
    Row,
    Transformed,
    operator_override,
    pipeline_topology,
)

__all__ = [
    "MAX_RETRIES",
    "Adjudicate",
    "ArtifactReady",
    "BadEmission",
    "Candidate",
    "CodeChunk",
    "Declaration",
    "FailureReason",
    "OperatorOverride",
    "OuterArtifact",
    "Recovered",
    "RetryExhausted",
    "Row",
    "Transformed",
    "TypecheckOk",
    "Verdict",
    "codesynth_composed_topology",
    "codesynth_inner_topology",
    "ensemble_topology",
    "make_adjudicator",
    "member",
    "operator_override",
    "pipeline_topology",
]
```

### Content assertions

- `uv run --locked --extra dev --python 3.12 python -c "import sys, substrate.examples.spec_references as p; [getattr(p, n) for n in p.__all__]; assert len(p.__all__) == 23; assert 'substrate.examples.spec_references.walkthrough' not in sys.modules"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/examples/spec_references/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "spec_references/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/spec_references/test_reference_topologies.py` returns 0

## done criteria

The package states the 23 public names of its three topologies, and the reference-topology tests pass.

## notes

- The 23 names are every name without a leading underscore that the three modules define (PEP 8, "Public and Internal Interfaces"). No two modules define the same one.
- After this card, importing `codesynth` also loads `models.model_call`, which `ensemble` and `pipeline` import. That module holds the `Responder` protocol and the request types; it is no adapter.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the builder reads.
- [x] `Emits` invents no tag.
- [x] The artifact contract is gradable.
- [x] No observation contract needed: behavior-preserving.
- [x] At most two files, one concept.
