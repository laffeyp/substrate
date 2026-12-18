---
id: 185
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 185 — the best-of-N loop moves to `topology.py`; the face imports it

## scope

Move the code of `src/substrate/topologies/best_of_n/__init__.py` to `src/substrate/topologies/best_of_n/topology.py`, its definitions unchanged, and make `__init__.py` a face that imports the package's six public names. `topology.py` opens with one plain sentence and imports `ViewName` from the module that defines it.

## prerequisites

- 028 (defines `ViewName` in `src/substrate/view/definition.py`)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rules 5 and 11
- `src/substrate/topologies/best_of_n/__init__.py`
- `src/substrate/topologies/best_of_n/contracts.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every function, class and constant keeps its body. The relative imports keep their dots: `topology.py` and `__init__.py` sit in the same package.
- `__all__` of the package keeps its six names, so every import from `substrate.topologies.best_of_n` still works.
- A run record names a body by `__qualname__`, which the move does not change.

## artifact contract

### Files created

- `src/substrate/topologies/best_of_n/topology.py`

### Files modified

- `src/substrate/topologies/best_of_n/__init__.py`

### Edits

First move the file:

```
git mv src/substrate/topologies/best_of_n/__init__.py src/substrate/topologies/best_of_n/topology.py
```

Every line number below is the number in the moved file before any edit.

**`src/substrate/topologies/best_of_n/topology.py`**, lines 3–27. Old:

```
"""best_of_n — the reusable best-of-N + correction loop (Wave-0 shared sub-topology).

Generalizes coding_flow's pattern: a seeder fans out N Drafts; each Candidate is validated by a
CALLER-SUPPLIED validator; when a round's N verdicts land, a judge selects the passing candidate
(-> Solved), feeds every failure back into a fresh round (-> N Drafts), or gives up (-> Exhausted).
The only model work on the DRAFT side is the drafter.

The validator is CODE by default — a gate, the SEARCH/REPLACE applier — never a model grading its
OWN work (the coding consumers: coding_flow, the swebench Repairer, code_evolution). The one
sanctioned exception is an INDEPENDENT judge: a model of a DISJOINT family from the drafter, for
prose/design where no mechanical check exists (finding #42, used by the program's
`best_of_n_verified` application). "Never a model" is about SELF-grading; a disjoint-family judge
is not self-grading. `Verdict.source` names which it was — `"gate"` / `"check"` / `"model"` — so a
reader can tell a real process exit from a model's 0/1 proxy (field added).

The shared 3-consumer contract (Draft / Candidate / Verdict / Solved / Exhausted, reused from
coding_flow per WORKING_AGREEMENT) lives in ONE place so the loop's currency / determinism
invariants cannot diverge across coding_flow, the swebench Repairer, and code_evolution (KIT_DIARY
finding 12). The CALLER supplies the drafter + validator FACTORIES (the work) and may override the
judge (terminal policy), the validator's extra schemas, and the termination.

coding_flow's migration onto this module is a later behavior-preserving refactor (#43); it is
untouched now — there are at most two copies of the wiring (coding_flow's original + this
canonical), never three.
"""
```

New:

```
"""The best-of-N loop as a Fragment: N drafts, a caller's validator, and a judge per round."""
```

**`src/substrate/topologies/best_of_n/topology.py`**, lines 42–56. Old:

```
from ...view.definition import View
from ..._support.names import ViewName
from ...topology.join import Join
from .contracts import Candidate, Draft, Exhausted, Solved, Verdict

__all__ = [
    "Draft",
    "Candidate",
    "Verdict",
    "Solved",
    "Exhausted",
    "best_of_n_fragment",
]

_Body = Callable[[Any], AsyncIterator[Any]]
```

New:

```
from ...view.definition import View, ViewName
from ...topology.join import Join
from .contracts import Candidate, Draft, Exhausted, Solved, Verdict

_Body = Callable[[Any], AsyncIterator[Any]]
```

**`src/substrate/topologies/best_of_n/__init__.py`**, written anew, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The best-of-N loop: the Fragment that runs it and the events it records."""

from .contracts import Candidate, Draft, Exhausted, Solved, Verdict
from .topology import best_of_n_fragment

__all__ = ["Candidate", "Draft", "Exhausted", "Solved", "Verdict", "best_of_n_fragment"]
```

### Content assertions

The first runs before the commit, while `HEAD` still holds the old file.

- `python3 -c "import ast,subprocess; f=lambda s:[ast.dump(n) for n in ast.parse(s).body[1:] if not isinstance(n,(ast.Import,ast.ImportFrom)) and '__all__' not in ast.unparse(n)]; p='src/substrate/topologies/best_of_n/'; assert f(subprocess.run(['git','show','HEAD:'+p+'__init__.py'],capture_output=True,text=True,check=True).stdout)==f(open(p+'topology.py').read())"`
- `sh -c '! grep -q "_support" src/substrate/topologies/best_of_n/topology.py'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.best_of_n as p; assert all(hasattr(p, n) for n in p.__all__) and len(p.__all__) == 6"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/best_of_n/topology.py src/substrate/topologies/best_of_n/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/best_of_n/topology.py or topologies/best_of_n/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`__init__.py` defines nothing and lists the six names, `topology.py` holds the old definitions unchanged, and the checks above exit 0.

## notes

The form ("Package faces") places the topology in `topology.py`, as `tool_loop/` has. A `git grep` over both repositories finds no import of `VERDICTS` or of a private name from the package, and no check that reads `best_of_n/__init__.py` from disk.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two files, one concept.
