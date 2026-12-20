---
id: 171
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 171 — the code review stands with the example topologies

## scope

`src/substrate/topologies/code_review/` becomes `example_topologies/code_review/`, with its record, and its tests follow. Its `ci_configuration.py` offers `RUNS` and `RECORDS`, as every example topology's does, because the records' scripts find it by its folder now. `substrate.topologies.code_review` stays for the one name substrate-ui imports, `DEFAULT_ROLES`.

## prerequisites

- 163 (moves the engine, and leaves the face this card changes)
- 166 (changes the contract this card changes)
- 112, 113 (change the imports of its tests)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The target tree", "The example topologies" and "The examples"
- `pyproject.toml`, as card 166 leaves it
- `src/substrate/topologies/__init__.py`, as card 163 leaves it
- `src/substrate/topologies/code_review/`, its three modules
- `example_topologies/debate/ci_configuration.py`, the pattern
- `scripts/gen_topology_records.py`, as card 161 leaves it
- `tests/test_installed_public_examples.py`, as card 161 leaves it
- `tests/topologies/code_review/`, the four tests that read the configuration

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `topology.py` changes only its imports: `code_review_topology` keeps `code`, `responders`, `judge`, `roles`, `quorum`, `deterministic`, `slow_roles` and `linger_seconds`.
- The CI run has the same code, stand-ins, quorum, slow roles and wait, and its record does not change.
- `substrate.topologies.code_review.DEFAULT_ROLES` is the same object as the new one.

## artifact contract

### Files created

- `example_topologies/code_review/`, by `git mv`, with `records/ci_mode.record`
- `tests/example_topologies/code_review/`, by `git mv`
- `src/substrate/topologies/code_review/__init__.py`, the old path

### Files modified

- `example_topologies/code_review/ci_configuration.py` and `__init__.py`
- `src/substrate/topologies/__init__.py`, `example_topologies/__init__.py`
- `scripts/gen_topology_records.py`, `tests/test_installed_public_examples.py`
- four tests of `tests/example_topologies/code_review/`, the names of the configuration
- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, two trees (checklist F4)
- every file that imports the folder, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv src/substrate/topologies/code_review example_topologies/code_review
git mv tests/topologies/code_review tests/example_topologies/code_review
```

2. The imports, the relative imports of what moved, and the path in a document:

```
git grep -lz 'substrate\.topologies\.code_review' -- ':(exclude)process' |
  xargs -0 perl -pi -e 's/\bsubstrate\.topologies\.code_review\b/example_topologies.code_review/g'
perl -pi -e 's/^from \.\.\.(?=[a-z])/from substrate./' example_topologies/code_review/topology.py
perl -pi -e 's#src/substrate/topologies/code_review/#example_topologies/code_review/#g' docs/adding-a-topology.md
```

3. **`example_topologies/code_review/ci_configuration.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review of a fixed function by stand-ins for its models, and the place of its record."""

from __future__ import annotations

from pathlib import Path
from typing import Unpack

from substrate import RunResult, Topology
from substrate.topology.runtime import RunOptions
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import Responder

from .topology import DEFAULT_ROLES, code_review_topology

RECORDS = Path(__file__).parent / "records"
CODE = "def f(x):\n    return x / 0\n"


def stand_in_reviewers() -> dict[str, Responder]:
    return {role: DeterministicResponder(seed=seed) for seed, role in enumerate(DEFAULT_ROLES)}


def stand_in_judge() -> Responder:
    return DeterministicResponder(seed=99)


def ci_mode_topology() -> Topology:
    return code_review_topology(
        CODE,
        responders=stand_in_reviewers(),
        judge=stand_in_judge(),
        quorum=3,
        slow_roles=frozenset({"correctness", "clarity"}),
        linger_seconds=0.5,
    )


async def ci_mode(record_root: Path, **options: Unpack[RunOptions]) -> RunResult:
    return await ci_mode_topology().run(record_root, **options)


RUNS = {"ci_mode": ci_mode}
```

**`example_topologies/code_review/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The code review: reviewers in their roles, a judge, and the events they record."""

from .topology import DEFAULT_ROLES, CritiquePosted, VerdictRendered, code_review_topology

__all__ = ["DEFAULT_ROLES", "CritiquePosted", "VerdictRendered", "code_review_topology"]
```

4. The old path, **`src/substrate/topologies/code_review/__init__.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The old path of `example_topologies.code_review`, kept for the modules that still import it."""

from example_topologies.code_review import DEFAULT_ROLES

__all__ = ["DEFAULT_ROLES"]
```

**`src/substrate/topologies/__init__.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The tool loop, and the old path of the code review."""

__all__ = ["code_review", "tool_loop"]
```

5. **`example_topologies/__init__.py`**. Old:

```python
    "code_evolution",
    "code_synthesis",
```

New:

```python
    "code_evolution",
    "code_review",
    "code_synthesis",
```

6. **`scripts/gen_topology_records.py`**, as card 161 leaves it. Old:

```
NAME is a topology: `example_topologies.debate` is the one in `example_topologies/debate/`. The
others are `code_review` and `swebench_repair`. With no NAME all are run. Each run starts from the
topology's CI configuration, and the new records take the place of those in its `records/` folder.
The wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is
stable.
```

New:

```
NAME is a topology: `example_topologies.debate` is the one in `example_topologies/debate/`. The one
of `research/` is `swebench_repair`. With no NAME all are run. Each run starts from the topology's
CI configuration, and the new records take the place of those in its `records/` folder. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
```

Old:

```python
    from research.swebench.solver.ci_configuration import swebench_repair_ci
    from example_topologies.code_review.ci_configuration import RECORD, ci_configuration

    return {
        "code_review": _topology_source(ci_configuration, RECORD),
        "swebench_repair": _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD),
    } | example_sources(REPO / "example_topologies")
```

New:

```python
    from research.swebench.solver.ci_configuration import swebench_repair_ci

    return {
        "swebench_repair": _topology_source(swebench_repair_ci, SWEBENCH_REPAIR_RECORD),
    } | example_sources(REPO / "example_topologies")
```

7. **`tests/test_installed_public_examples.py`**. In `_PROBE`. Old:

```python
from example_topologies.code_review.ci_configuration import RECORD

checkouts = Path(sys.argv[1])
```

New:

```python
from example_topologies.code_review.ci_configuration import RECORDS

RECORD = RECORDS / "ci_mode.record"
checkouts = Path(sys.argv[1])
```

In `_REVIEW`. Old:

```python
from example_topologies.code_review.ci_configuration import ci_configuration

topology = ci_configuration()
```

New:

```python
from example_topologies.code_review.ci_configuration import ci_mode_topology

topology = ci_mode_topology()
```

8. The four tests, by one command, and one import by hand:

```
perl -pi -e 's/\bci_configuration import RECORD, ci_configuration\b/ci_configuration import RECORDS, ci_mode_topology/; s/\bci_configuration import ci_configuration\b/ci_configuration import ci_mode_topology/; s/\bci_configuration\(\)/ci_mode_topology()/g; s/-fresh", ci_configuration\)/-fresh", ci_mode_topology)/; s/\bRECORD(?=\.exists)/(RECORDS \/ "ci_mode.record")/; s/(?<![\w.])RECORD(?!\w)/RECORDS \/ "ci_mode.record"/g' tests/example_topologies/code_review/test_code_review_declared.py tests/example_topologies/code_review/test_code_review_golden_master.py tests/example_topologies/code_review/test_code_review_join.py
```

In `test_code_review_golden_master.py` the path that is asked whether it exists stands in parentheses: `assert (RECORDS / "ci_mode.record").exists()`.

**`test_code_review_quorum.py`**. Old:

```python
from example_topologies.code_review import DEFAULT_ROLES, RECORD, code_review_topology
```

New:

```python
from example_topologies.code_review import DEFAULT_ROLES, code_review_topology
from example_topologies.code_review.ci_configuration import RECORDS
```

Old:

```python
    result = CliRunner().invoke(main, [*command, str(RECORD)])
```

New:

```python
    result = CliRunner().invoke(main, [*command, str(RECORDS / "ci_mode.record")])
```

9. **`FORM-substrate.md`**. In "The target tree". Old:

```
  topologies/
    code_review/topology.py
```

New:

```
  topologies/
```

In the tree of "The examples". Old:

```
  code_synthesis/
    __init__.py
```

New:

```
  code_review/
    __init__.py
    ci_configuration.py
    topology.py
    records/
  code_synthesis/
    __init__.py
```

10. **`pyproject.toml`**. The ignores. Old:

```toml
"src/substrate/topologies/**" = ["ANN401"]
```

New:

```toml
"src/substrate/topologies/**" = ["ANN401"]
"example_topologies/code_review/**" = ["ANN401"]
```

"reusable topologies import no examples, research or CLI". Old:

```toml
forbidden_modules = ["example_topologies", "research", "substrate_command_line"]
```

New:

```toml
forbidden_modules = ["research", "substrate_command_line"]
```

"public package does not import the examples, private UI or research". Old:

```toml
forbidden_modules = ["example_topologies", "topologies", "launch", "daemon", "server", "orchestration", "research"]
```

New:

```toml
forbidden_modules = ["example_topologies", "topologies", "launch", "daemon", "server", "orchestration", "research"]
ignore_imports = ["substrate.topologies.** -> example_topologies.**"]
```

"the packages beside the core stand in layers, and the core imports none of them", in its `ignore_imports`. Old:

```toml
  "substrate.topologies.** -> substrate_language_models.**",
```

New:

```toml
  "substrate.topologies.** -> example_topologies.**",
  "substrate.topologies.** -> substrate_language_models.**",
```

"an example topology imports no other but the engine it configures", as card 166 leaves it. Old:

```toml
  "example_topologies.coding_flow.** -> example_topologies.best_of_n",
]
```

New:

```toml
  "example_topologies.coding_flow.** -> example_topologies.best_of_n",
  "example_topologies.fanout_review.** -> example_topologies.code_review",
]
```

11. The format:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -n "substrate\.topologies\.code_review" -- "*.py" "*.md" ":(exclude)process"'`
- `sh -c '! git grep -nwE "RECORD|ci_configuration\(\)" -- tests/example_topologies/code_review example_topologies/code_review scripts'`
- `test -d example_topologies/code_review/records/ci_mode.record`
- `uv run --locked --extra dev --python 3.12 python -c 'import substrate.topologies.code_review as old, example_topologies.code_review as new; assert old.DEFAULT_ROLES is new.DEFAULT_ROLES'`
- `sh -c 'git add -A example_topologies && uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)" example_topologies.code_review swebench_repair'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel" tests/example_topologies/code_review tests/example_topologies/fanout_review tests/scripts/test_gen_topology_records.py tests/test_structure.py tests/test_installed_public_examples.py` returns 0

## observation contract

`tests/test_installed_public_examples.py` builds the wheel, installs it in an empty environment, reads the record from where it is installed, and runs the review with the command `substrate`.

## rules

- 5: the old path names what substrate-ui takes from it.
- 9: the old path is the one part of `substrate` that reads the package above it, and each contract names that line. `closing` takes it out.
- 12: the review, its record and its stand-ins are made in one place.

## done criteria

The code review is defined once, in `example_topologies/`, and the records' scripts find it as they find the others.

## notes

`RECORD` and `ci_configuration` become `RECORDS` and `ci_mode_topology`, the names every example topology gives them. Both leave the face with the record's path; a face names the class and its events.

In substrate-ui at `c8944615`, `launch/builders.py`, `scripts/run_fanout_review.py`, `substrate_boundary.py` and two tests import `DEFAULT_ROLES`, and nothing else of the folder.

The face of `substrate.topologies` named `code_review_topology` and `tool_loop_topology`. Nothing imports either from there, in this repository or in substrate-ui, so it lists its two folders.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.
