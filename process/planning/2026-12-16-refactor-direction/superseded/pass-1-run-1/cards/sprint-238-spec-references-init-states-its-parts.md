# Sprint 238 — `spec_references/__init__.py` states the package's parts

```yaml
---
id: 238
status: pending
phase: 1
pass_kind: architecture
---
```

Kind: change (an `__init__.py` that states its package). Written against substrate `fbddbee4`. No card before this one changes the file.

## scope

Fill the header-only `src/substrate/examples/spec_references/__init__.py` (two licence lines) with one plain sentence, imports of the four names that modules outside the package take from it, and an `__all__` listing them. The property to check: the file has an `import` and an `__all__`, `__all__` holds exactly the four names, each is the object its submodule defines, and the reference-topology tests pass.

## prerequisites

- none. Deck order: after 237.

## context_files

The builder reads `../sdd-kit-3/AGENTS.md` and this card, then:

- `src/substrate/examples/spec_references/__init__.py` (2 lines)
- `src/substrate/examples/spec_references/codesynth.py`, `ensemble.py`, `pipeline.py` (read only; the names imported)
- `src/substrate/examples/spec_references/walkthrough.py` (read only; why it is not imported)

## signal contract

### Emits

None — behavior-preserving. No tag in `process/signals/current.json` changes.

### Consumes

- the files above

### Invariants

- `process/signals/current.json` is not modified.
- Lines 1–2, the licence header, are not changed.
- `walkthrough.py` is not imported by `__init__.py`.
- No file other than the one named below changes.

## artifact contract

### Files created

- none

### Files modified

- `src/substrate/examples/spec_references/__init__.py`

### Steps

1. After line 2 (`# Copyright (C) 2026 Peter Laffey`), append lines 3–14; the file becomes 14 lines.

   Old (the whole file):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

   New (the whole file):

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The three reference topologies: ensemble, pipeline and code synthesis."""

from substrate.examples.spec_references.codesynth import codesynth_composed_topology
from substrate.examples.spec_references.ensemble import ensemble_topology
from substrate.examples.spec_references.pipeline import operator_override, pipeline_topology

__all__ = [
    "codesynth_composed_topology",
    "ensemble_topology",
    "operator_override",
    "pipeline_topology",
]
```

### Content assertions

- `sed -n 3p src/substrate/examples/spec_references/__init__.py` prints `"""The three reference topologies: ensemble, pipeline and code synthesis."""`.
- `test "$(wc -l < src/substrate/examples/spec_references/__init__.py | tr -d ' ')" = 14` returns 0.
- `sh -c "grep -qE '^(from|import) ' src/substrate/examples/spec_references/__init__.py && grep -q '__all__' src/substrate/examples/spec_references/__init__.py"` returns 0.
- `sh -c "! grep -q 'walkthrough' src/substrate/examples/spec_references/__init__.py"` returns 0.
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.examples.spec_references as p, substrate.examples.spec_references.codesynth as c, substrate.examples.spec_references.ensemble as e, substrate.examples.spec_references.pipeline as q; assert p.__all__ == ['codesynth_composed_topology', 'ensemble_topology', 'operator_override', 'pipeline_topology']; assert p.codesynth_composed_topology is c.codesynth_composed_topology and p.ensemble_topology is e.ensemble_topology and p.operator_override is q.operator_override and p.pipeline_topology is q.pipeline_topology"` returns 0.

### Command exit codes

Each from the repository root, each returns 0:

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/examples/spec_references/__init__.py`
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/examples/spec_references/__init__.py`
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/examples/spec_references/__init__.py`
- `sh -c "uv run --locked --extra dev --python 3.12 python -W error::RuntimeWarning -m substrate.examples.spec_references.walkthrough > /dev/null; test \$? -eq 64"` (with no arguments the runner prints its usage and exits 64; a `runpy` RuntimeWarning, raised as an error, would exit 1)
- `uv run --locked --extra dev --python 3.12 python -m pytest tests/examples/spec_references -q`

## observation contract

- The pytest command reports `4 passed`, as at `fbddbee4`.
- No record changes by design: the reference topologies are built by the same functions. The full suite, the project-wide gates and the record comparison run at chunk close (checklist G), not by this card (direction 25).

## done criteria

The package's `__init__.py` opens with one plain sentence, imports its four public names and lists them in `__all__`, and every command above returns 0.

## notes

- Direction 6: "An `__init__.py` holding only a header or a docstring counts as empty"; the plan, pass 1: a package's `__init__.py` "imports the package's public parts and lists them in `__all__`". This deck's Settled 2 says which names are stated and why.
- The four names are those imported from the package's submodules by modules outside it, found with `git grep -nE "from substrate\.examples\.spec_references\.[a-z_]+ import" -- '*.py'` at `fbddbee4`: `scripts/gen_walkthrough_records.py:21,37,52`, `tests/examples/spec_references/test_reference_topologies.py:11-13,128` and `tests/examples/test_real_model_demos.py:14-16`.
- `walkthrough.py` is the target of `python -m`; importing it from the package would make `runpy` warn that it was "found in sys.modules after import of package … but prior to execution" (CPython `Lib/runpy.py`). It imports `_complete_defs`, a private name of `codesynth.py`, which is not stated.
- Import order cannot cycle: `codesynth.py`, `ensemble.py` and `pipeline.py` import nothing from this package.

## self-review checklist

- [x] Scope is concrete and bounded.
- [x] `context_files` covers everything the Agent needs to read.
- [x] Signal contract's `Emits` list references only tags in `process/signals/current.json` (none).
- [x] Artifact contract is gradable.
- [x] `pass_kind: architecture`; the observation contract is present all the same.
- [x] Sprint sweet spot honored: 1 file, one concept.
