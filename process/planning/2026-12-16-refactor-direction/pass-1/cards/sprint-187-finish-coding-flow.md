---
id: 187
status: pending
phase: 1
pass_kind: architecture
---

# Sprint 187 — the coding flow topology moves to `topology.py`; the face imports it

## scope

Move the code of `src/substrate/topologies/coding_flow/__init__.py` to `src/substrate/topologies/coding_flow/topology.py`, its definitions unchanged, and make `__init__.py` a face that imports the names code outside the package uses, with the types they return. `topology.py` opens with one plain sentence and imports `describe_error` from `substrate/utils.py`. The three tests that read the old file or import a name the face does not carry name `topology.py` in the same card.

## prerequisites

- 002 (moves `describe_error` into `src/substrate/utils.py`)
- 185 (makes `best_of_n/__init__.py` the face `topology.py` imports from)

## context_files

- `../sdd-kit-3/AGENTS.md`
- `../standards/python-form.md`, rules 2, 5 and 11
- `src/substrate/topologies/coding_flow/__init__.py`
- `src/substrate/topologies/coding_flow/gate.py`
- `src/substrate/topologies/coding_flow/task.py`
- `tests/agents/patterns/test_coding_flow.py`
- `tests/agents/patterns/test_coding_flow_declared.py`
- `tests/agents/patterns/test_coding_flow_drafter_failure.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every function and constant keeps its body. The relative imports keep their dots: `topology.py` and `__init__.py` sit in the same package.
- Every name that `src`, `research`, `scripts` or substrate-ui imports from the package or its modules today keeps its path.
- In the tests only three imports and one path change; no test or assertion is removed or weakened.
- A run record names a body by `__qualname__`, which the move does not change.

## artifact contract

### Files created

- `src/substrate/topologies/coding_flow/topology.py`

### Files modified

- `src/substrate/topologies/coding_flow/__init__.py`
- `tests/agents/patterns/test_coding_flow.py`
- `tests/agents/patterns/test_coding_flow_declared.py`
- `tests/agents/patterns/test_coding_flow_drafter_failure.py`

### Edits

First move the file:

```
git mv src/substrate/topologies/coding_flow/__init__.py src/substrate/topologies/coding_flow/topology.py
```

Every line number below is the number before any edit of this card, in the moved file for `topology.py`.

**`src/substrate/topologies/coding_flow/topology.py`**, lines 3–30. Old:

```
"""coding_flow — best-of-N code generation with build-validation and a correction loop.

The precursor (prompt-factory) orchestrated open-source models to write code ONE candidate at a
time, validated by a project build. This topology generalizes that and adds the thing Substrate
makes free that a sequential orchestrator can't: N candidates drafted CONCURRENTLY — typically one
from each of N DIFFERENT models (an ensemble: qwen-coder, deepseek, llama, … each with its own
strengths and failure modes — that heterogeneity, not just sampling temperature, is where best-of-N
gets its diversity) — each build-validated in parallel, the passing one selected; and on a round
where none pass, the gate failures are fed back into a fresh round of N drafters, bounded. The whole
search — every candidate, every gate run, every correction round — is one replayable record.

Heterogeneous by the rule: DRAFTING (initial + correction) is the only model work. SEEDING,
VALIDATION (running the gate), SELECTING, and CORRECTING are deterministic code — the truth is a
test run, never an LLM's opinion of its own code.

    seeder ─N×Draft─▶ drafter (MODEL) ─Candidate─▶ validator (runs the GATE) ─Verdict─┐
                         ▲                                                            │
       Draft(round+1, failures) ◀── judge ◀──[round done, none passed, rounds left]──┤
                          Exhausted ◀── judge ◀──[round done, none passed, out of rounds]
                             Solved ◀── judge ◀──[round done, one passed]─────────────┘

The judge fires ONCE per round, after all N verdicts land — so the full best-of-N comparison is on
the record before it selects, corrects, or gives up.

The flow is NOT replay-deterministic (the gate is a real subprocess — variable timing, so verdict
order varies); it is OUTCOME-deterministic in CI (a known-good candidate passes -> Solved). So it is
a RUN-and-observe demo, not a committed-record replay demo — `deterministic=False` is honest.
"""
```

New:

```
"""Coding flow as a Topology: N models draft code, a gate tests each, and failures are retried."""
```

**`src/substrate/topologies/coding_flow/topology.py`**, line 40. Old:

```
from ..._support.errors import describe_error
```

New:

```
from ...utils import describe_error
```

**`src/substrate/topologies/coding_flow/topology.py`**, lines 50–58. Old:

```
from .task import CodingTask, kvstore_task

__all__ = [
    "coding_flow_topology",
    "ci_responders",
    "walkthrough_responders",
]

_Body = Callable[[Any], AsyncIterator[Any]]
```

New:

```
from .task import CodingTask, kvstore_task

_Body = Callable[[Any], AsyncIterator[Any]]
```

**`src/substrate/topologies/coding_flow/__init__.py`**, written anew, whole text:

```
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The coding flow: its topology, the gate that tests each draft, and the coding task."""

from .gate import GateResult, parse_artifacts, run_gate, sanitize_candidate_artifacts
from .task import CodingTask, kvstore_task
from .topology import coding_flow_topology, walkthrough_responders

__all__ = [
    "CodingTask",
    "GateResult",
    "coding_flow_topology",
    "kvstore_task",
    "parse_artifacts",
    "run_gate",
    "sanitize_candidate_artifacts",
    "walkthrough_responders",
]
```

**`tests/agents/patterns/test_coding_flow.py`**, lines 16–20. Old:

```
from substrate.topologies.coding_flow import (
    ci_responders,
    coding_flow_topology,
    walkthrough_responders,
)
```

New:

```
from substrate.topologies.coding_flow import coding_flow_topology, walkthrough_responders
from substrate.topologies.coding_flow.topology import ci_responders
```

**`tests/agents/patterns/test_coding_flow.py`**, line 208. Old:

```
    assert not sites_writing_a_repr(["topologies/coding_flow/__init__.py"])
```

New:

```
    assert not sites_writing_a_repr(["topologies/coding_flow/topology.py"])
```

**`tests/agents/patterns/test_coding_flow_declared.py`**, line 13. Old:

```
from substrate.topologies.coding_flow import ci_responders, coding_flow_topology
```

New:

```
from substrate.topologies.coding_flow import coding_flow_topology
from substrate.topologies.coding_flow.topology import ci_responders
```

**`tests/agents/patterns/test_coding_flow_drafter_failure.py`**, line 16. Old:

```
from substrate.topologies.coding_flow import _drafter_body
```

New:

```
from substrate.topologies.coding_flow.topology import _drafter_body
```

### Content assertions

The first runs before the commit, while `HEAD` still holds the old file.

- `python3 -c "import ast,subprocess; f=lambda s:[ast.dump(n) for n in ast.parse(s).body[1:] if not isinstance(n,(ast.Import,ast.ImportFrom)) and '__all__' not in ast.unparse(n)]; p='src/substrate/topologies/coding_flow/'; assert f(subprocess.run(['git','show','HEAD:'+p+'__init__.py'],capture_output=True,text=True,check=True).stdout)==f(open(p+'topology.py').read())"`
- `sh -c '! grep -q "_support" src/substrate/topologies/coding_flow/topology.py'`
- `grep -q 'describe_error(exc)' src/substrate/topologies/coding_flow/topology.py`
- `sh -c '! grep -rq "coding_flow/__init__" tests'`
- `uv run --locked --extra dev --python 3.12 python -c "import substrate.topologies.coding_flow as p; assert all(hasattr(p, n) for n in p.__all__) and len(p.__all__) == 8"`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check src/substrate/topologies/coding_flow/topology.py src/substrate/topologies/coding_flow/__init__.py tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check src/substrate/topologies/coding_flow/topology.py src/substrate/topologies/coding_flow/__init__.py tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --config ruff-form.toml src/substrate/topologies/coding_flow/topology.py src/substrate/topologies/coding_flow/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy src/substrate/topologies/coding_flow/topology.py src/substrate/topologies/coding_flow/__init__.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/test_structure.py --runxfail -k "topologies/coding_flow/topology.py or topologies/coding_flow/__init__.py"` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/agents/patterns/test_coding_flow.py tests/agents/patterns/test_coding_flow_declared.py tests/agents/patterns/test_coding_flow_drafter_failure.py -m "not realmodel"` returns 0

## observation contract

None; the card changes no behavior.

## done criteria

`__init__.py` defines nothing and lists the eight names, `topology.py` holds the old definitions unchanged, the three tests read and import `topology.py`, and the checks above exit 0.

## notes

`src/substrate/examples/code_evolution.py` (lines 68–73) and `research/assay/coding.py` (lines 38–44) import seven of the eight names; `run_gate` returns `GateResult`. Only tests use `ci_responders` and `_drafter_body`, so the face does not carry them. Without the change at line 208, that test would read the new face, which writes no failure text, and pass having checked nothing. The card touches five files because the move and the importers it breaks are one concept.

This card runs before 306 and 307, which finish the three tests. Their old blocks are the docstrings at lines 3–8, 3–9 and 3–10, above every line changed here, so their text and line numbers still hold. The linters of `ruff-form.toml` run on the three tests there.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One concept: a move and the three importers it breaks.
