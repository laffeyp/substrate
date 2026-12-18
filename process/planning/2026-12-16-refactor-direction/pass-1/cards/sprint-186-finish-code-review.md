---
id: 186
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 186 — the code review topology moves to `topology.py`; the face imports it

## scope

Move the code of `src/substrate/topologies/code_review/__init__.py` to `src/substrate/topologies/code_review/topology.py`, its definitions unchanged, and make `__init__.py` a face that imports the names code outside the package uses. `topology.py` opens with one plain sentence and imports `ViewName` from the module that defines it.

## prerequisites

- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rules 5 and 11
- `src/substrate/topologies/code_review/__init__.py`
- `src/substrate/topologies/code_review/ci_configuration.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every function, class and constant keeps its body. The relative imports keep their dots: `topology.py` and `__init__.py` sit in the same package.
- `DEFAULT_ROLES` and `code_review_topology` still import from `substrate.topologies.code_review`, which substrate-ui, the tests and `ci_configuration.py` use.
- `from substrate.topologies.code_review import ci_configuration` still gives the submodule, as `tests/examples/test_topology_pressure.py` uses it.

## artifact contract

### Files created

- `src/substrate/topologies/code_review/topology.py`

### Files modified

- `src/substrate/topologies/code_review/__init__.py`

### Edits

First move the file:

```
git mv src/substrate/topologies/code_review/__init__.py src/substrate/topologies/code_review/topology.py
```

Every line number below is the number in the moved file before any edit.

**`src/substrate/topologies/code_review/topology.py`**, lines 3–20. Old:

```
"""Code review topology — N-LLM ensemble with role-distinct system prompts (Sprint 130).

Five reviewer Producers (security, performance, style, correctness, clarity) stream
critiques in parallel; a Bus-view Predicate ("≥ quorum critiques") fires a single judge
Producer (Once) that renders a verdict grounded in the critiques it saw; on the judge's
completion, cancel-all-others cancels any reviewers still running; all-completed finalises.

This is R-1's ensemble+adjudicator shape with role differentiation: the members are no longer
interchangeable candidates answering one question, they are role-specialized reviewers, and
the adjudicator is a judge that renders a typed decision citing the roles that critiqued.

Dual-mode (the §8 discipline): hand each reviewer a DeterministicResponder (CI — proves the
wiring; every kind flagged deterministic so the record's replay ceiling stays "3a") or a real
local LLM per role (walkthrough — proves the role-distinct critique claim). The cancellation
facet is demonstrated on the topology's OWN record: designate `slow_roles` that linger before
yielding, so when the fast quorum fires the judge, the lingerers are still running and become
real victims for cancel-all-others (substrate.ProducerCancelled lands for each).
"""
```

New:

```
"""Code review as a Topology: role reviewers in parallel, and a judge once a quorum critiques."""
```

**`src/substrate/topologies/code_review/topology.py`**, lines 39–40. Old:

```
from ...view.definition import View
from ..._support.names import ViewName
```

New:

```
from ...view.definition import View, ViewName
```

**`src/substrate/topologies/code_review/__init__.py`**, written anew, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review topology, its reviewer roles and its CI configuration."""

from .topology import DEFAULT_ROLES, code_review_topology

__all__ = ["DEFAULT_ROLES", "code_review_topology"]
```

### Content assertions

The first runs before the commit, while `HEAD` still holds the old file.

- `python3 -c "import ast,subprocess; f=lambda s:[ast.dump(n) for n in ast.parse(s).body[1:] if not isinstance(n,(ast.Import,ast.ImportFrom))]; p='src/substrate/topologies/code_review/'; assert f(subprocess.run(['git','show','HEAD:'+p+'__init__.py'],capture_output=True,text=True,check=True).stdout)==f(open(p+'topology.py').read())"`
- `sh -c '! grep -q "_support" src/substrate/topologies/code_review/topology.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import types; import substrate.topologies.code_review as p; from substrate.topologies.code_review import ci_configuration; assert all(hasattr(p, n) for n in p.__all__) and isinstance(ci_configuration, types.ModuleType)"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/code_review/topology.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/code_review/topology.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/code_review/topology.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/code_review/topology.py src/substrate/topologies/code_review/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/code_review/topology.py or topologies/code_review/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_code_review.py tests/agents/patterns/test_code_review_declared.py tests/agents/patterns/test_code_review_golden_master.py tests/agents/patterns/test_code_review_join.py tests/examples/test_topology_replay.py tests/examples/test_topology_pressure.py` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`__init__.py` defines nothing and lists the two names, `topology.py` holds the old definitions unchanged, and the checks above exit 0.

## notes

`CRITIQUES`, `CritiquePosted` and `VerdictRendered` have no importer, so the face leaves them out; they are in `topology.py`. A `git grep` over both repositories finds no import of a private name from the package, and no check that reads `code_review/__init__.py` from disk. Card 194 adds `RECORD`, which needs `ci_configuration.py` to import from `topology.py` first.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
