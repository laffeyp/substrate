---
id: 161
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 161 — the examples are the example topologies

## scope

`examples/` becomes `example_topologies/`, with its folders, modules and records unchanged, and `tests/examples/` becomes `tests/example_topologies/`. Every import, every package named in a string, every command, the records' scripts and every setting that names the folder follow in the same commit. The module paths substrate-ui imports stay in `examples/` as re-exports.

## prerequisites

- 012, 014, 061, 112, 113, 123 (change the same imports, `pyproject.toml` and `tests/test_structure.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, "The example topologies" and "The examples"
- `pyproject.toml`, as card 123 leaves it
- `tests/test_structure.py`, as card 112 leaves it
- `scripts/gen_topology_records.py`
- `examples/__init__.py`, `examples/prompts.py` and `examples/README.md`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- No example changes but for the name of the package. Each keeps its class, parameters, events, fields, flags and records.
- `python -m example_topologies.<name>` takes the flags that `python -m examples.<name>` took.
- `substrate run --topology-module example_topologies/ci_configurations.py:<name>` runs the eleven names it ran.
- The extra of the distribution keeps its name, `examples`.
- Every name substrate-ui imports from `examples` is still found there and is the same object, and `prompt_environment` there still finds a package by its old name.

## artifact contract

### Files created

- `example_topologies/`, by `git mv`
- `tests/example_topologies/`, by `git mv`
- the old path: eight files under `examples/`, step 5

### Files modified

- `pyproject.toml`
- `process/planning/2026-12-16-refactor-direction/FORM-substrate.md`, the section "The examples" (checklist F4)
- `tests/test_structure.py`, `tests/test_installed_public_examples.py`, `scripts/gen_topology_records.py`
- every other file that names the folder, by the command of step 2

### Edits

Run from the root of the repository, in this order.

1. The move:

```
git mv examples example_topologies
git mv tests/examples tests/example_topologies
```

2. The imports, the packages named in strings, the commands and the paths:

```
git grep -lz 'examples' -- ':(exclude)process' ':(exclude)research' ':(exclude)docs/specs' ':(exclude)docs/proof' ':(exclude)CHANGELOG.md' ':(exclude)pyproject.toml' ':(exclude)uv.lock' ':(exclude)*.json' ':(exclude)*.jsonl' |
  xargs -0 perl -pi -e '
    next if /^\*\*What changed from the previous round/;
    s{\btests/examples\b}{tests/example_topologies}g;
    s{(?<![\w./])examples(?=/|\.[a-z_\{<])}{example_topologies}g;
    s{(?<=\.\./)examples(?=/)}{example_topologies}g;
    s{^(import|from) examples\b}{$1 example_topologies};
  '
perl -pi -e '
  if (/^## The examples$/ .. /^## Homes/) {
    s{\btests/examples\b}{tests/example_topologies}g;
    s{(?<![\w./])examples(?=/|\.[a-z_\{<])}{example_topologies}g;
  }
' process/planning/2026-12-16-refactor-direction/FORM-substrate.md
```

3. What the command leaves to the hand.

**`example_topologies/best_of_n_verified/__main__.py`**, line 3. New:

```python
"""Runs best-of-N verified as a command; its `--help` lists the flags."""
```

**`example_topologies/research_sweep/__main__.py`**, line 3. New:

```python
"""Runs the research sweep as a command; its `--help` lists the arguments."""
```

**`scripts/gen_topology_records.py`**, lines 8–12, as step 2 leaves them. Old:

```
NAME is a topology: `example_topologies.debate` is the one in the folder `example_topologies/debate/`. The others are
`code_review` and `swebench_repair`. With no NAME all are run. Each run starts from the topology's
CI configuration, and the new records take the place of those in its `records/` folder. The
wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is stable.
```

New:

```
NAME is a topology: `example_topologies.debate` is the one in `example_topologies/debate/`. The
others are `code_review` and `swebench_repair`. With no NAME all are run. Each run starts from the
topology's CI configuration, and the new records take the place of those in its `records/` folder.
The wall-clock `t`, the run id and the instance ids differ on each run; the event sequence is
stable.
```

In the same file. Old:

```python
    } | example_sources(REPO / "examples")
```

New:

```python
    } | example_sources(REPO / "example_topologies")
```

**`tests/test_structure.py`**. Old:

```python
EXAMPLES_DIR = ROOT / "examples"
```

New:

```python
EXAMPLES_DIR = ROOT / "example_topologies"
```

Old:

```python
    folders = {path.parent.name for path in (TESTS_DIR / "examples").glob("*/test_*.py")}
```

New:

```python
    folders = {path.parent.name for path in (TESTS_DIR / EXAMPLES_DIR.name).glob("*/test_*.py")}
```

**`example_topologies/README.md`**, lines 1–5. Old:

```
# Examples

Each folder here is one topology that runs from the command line and leaves a run record. The
package installs them as `examples`, with the extra of that name. Run them from the
repository's root:
```

New:

```
# Example topologies

Each folder here is one topology that runs from the command line and leaves a run record. The
package installs them as `example_topologies`, with the extra `examples`. Run them from the
repository's root:
```

4. **`pyproject.toml`**, quoted as card 123 leaves it.

The wheel's `packages` and mypy's `files`. The old text stands once in each of the two. Old:

```toml
  "src/substrate_tools",
  "examples",
]
```

New, in both:

```toml
  "src/substrate_tools",
  "example_topologies",
  "examples",
]
```

The source distribution. Old:

```toml
  "/examples",
```

New:

```toml
  "/example_topologies",
  "/examples",
```

The import contracts, their packages. Old:

```toml
  "substrate_tools",
  "examples",
]
```

New:

```toml
  "substrate_tools",
  "example_topologies",
]
```

"general computation imports no adapters, concrete topologies, examples or research". Old:

```toml
forbidden_modules = ["substrate.models", "substrate.tools", "substrate.topologies", "examples", "research"]
```

New:

```toml
forbidden_modules = ["substrate.models", "substrate.tools", "substrate.topologies", "example_topologies", "research"]
```

"adapters import no product topology, examples or CLI". Old:

```toml
forbidden_modules = ["substrate.topologies", "examples", "substrate_command_line", "research"]
```

New:

```toml
forbidden_modules = ["substrate.topologies", "example_topologies", "substrate_command_line", "research"]
```

"reusable topologies import no examples, research or CLI". Old:

```toml
forbidden_modules = ["examples", "research", "substrate_command_line"]
```

New:

```toml
forbidden_modules = ["example_topologies", "research", "substrate_command_line"]
```

"public package does not import the examples, private UI or research". Old:

```toml
forbidden_modules = ["examples", "topologies", "launch", "daemon", "server", "orchestration", "research"]
```

New:

```toml
forbidden_modules = ["example_topologies", "topologies", "launch", "daemon", "server", "orchestration", "research"]
```

"the packages beside the core stand in layers, and the core imports none of them". Old:

```toml
  "examples | substrate_command_line",
```

New:

```toml
  "example_topologies | substrate_command_line",
```

"examples do not import CLI". Old:

```toml
source_modules = ["examples"]
```

New:

```toml
source_modules = ["example_topologies"]
```

The last contract. Old:

```toml
name = "an example imports no other example but the conversation engine"
type = "independence"
modules = ["examples.*"]
ignore_imports = [
  "examples.** -> examples.command_line",
  "examples.ci_configurations -> examples.**",
  "examples.** -> examples.prompts",
  "examples.** -> examples.recorded_events",
  "examples.** -> examples.responders",
  "examples.** -> examples.conversation",
  "examples.** -> examples.conversation.**",
]
```

New:

```toml
name = "an example topology imports no other but the engine it configures"
type = "independence"
modules = ["example_topologies.*"]
ignore_imports = [
  "example_topologies.** -> example_topologies.command_line",
  "example_topologies.ci_configurations -> example_topologies.**",
  "example_topologies.** -> example_topologies.prompts",
  "example_topologies.** -> example_topologies.recorded_events",
  "example_topologies.** -> example_topologies.responders",
  "example_topologies.** -> example_topologies.conversation",
  "example_topologies.** -> example_topologies.conversation.**",
]
```

5. The old path. `examples/py.typed` is new and empty (PEP 561). Each other file is new and begins with these two lines, which are not repeated below:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
```

**`examples/__init__.py`**:

```python
"""The old path of `example_topologies`, kept for the modules that still import it."""

__all__ = ["best_of_n_verified", "fanout_review", "prompts", "research_sweep"]
```

**`examples/prompts.py`**:

```python
"""The old path of `example_topologies.prompts`, which also takes the old names of the packages."""

from __future__ import annotations

from jinja2 import Environment

from example_topologies import prompts


def prompt_environment(*packages: str) -> Environment:
    return prompts.prompt_environment(*(_new_name(package) for package in packages))


def _new_name(package: str) -> str:
    if not package.startswith("examples."):
        return package
    return f"example_topologies.{package.removeprefix('examples.')}"
```

**`examples/best_of_n_verified/__init__.py`**:

```python
"""The old path of `example_topologies.best_of_n_verified`."""

from example_topologies.best_of_n_verified import (
    BestOfNVerified,
    read_verdict,
    verify_by_check,
    verify_by_model,
)

__all__ = ["BestOfNVerified", "read_verdict", "verify_by_check", "verify_by_model"]
```

**`examples/fanout_review/__init__.py`**:

```python
"""The old path of `example_topologies.fanout_review`."""

from example_topologies.fanout_review import FanoutReview, ReviewSubject

__all__ = ["FanoutReview", "ReviewSubject"]
```

**`examples/fanout_review/command_line.py`**:

```python
"""The old path of `example_topologies.fanout_review.command_line`."""

from example_topologies.fanout_review.command_line import DEFAULT_COMMIT, changed_files

__all__ = ["DEFAULT_COMMIT", "changed_files"]
```

**`examples/research_sweep/__init__.py`**:

```python
"""The old path of `example_topologies.research_sweep`."""

from example_topologies.research_sweep import Document, ResearchSweep

__all__ = ["Document", "ResearchSweep"]
```

**`examples/research_sweep/command_line.py`**:

```python
"""The old path of `example_topologies.research_sweep.command_line`."""

from example_topologies.research_sweep.command_line import read_document

__all__ = ["read_document"]
```

6. The format, because the longer name changes where a line breaks:

```
git diff HEAD --name-only -z --diff-filter=AMR -- '*.py' | xargs -0 uv run --locked --extra dev --python 3.12 ruff format
```

### Content assertions

- `sh -c '! git grep -nE "^ *(from|import) examples|\"examples\.|python -m examples\." -- ":(exclude)process" ":(exclude)examples" ":(exclude)RUNBOOK-2026-12-19-substrate-r7.md"'` — `examples/prompts.py` holds the old name, which it turns into the new one
- `sh -c 'test "$(grep -c "examples\.<name>" RUNBOOK-2026-12-19-substrate-r7.md)" -eq 1'` — line 15 tells what pass 4 did, and stays
- `sh -c 'test ! -e tests/examples && test ! -e examples/debate && test -d example_topologies/debate/records/ci_mode.record'`
- `grep -q "src/ example_topologies/ scripts/" .githooks/pre-commit`
- The old paths give the objects of the new ones, and a package is found by its old name:

```
uv run --locked --extra dev --python 3.12 python -c '
from importlib import import_module
for path in ("best_of_n_verified", "fanout_review", "fanout_review.command_line",
             "research_sweep", "research_sweep.command_line"):
    old, new = import_module(f"examples.{path}"), import_module(f"example_topologies.{path}")
    assert all(getattr(old, name) is getattr(new, name) for name in old.__all__), path
from examples.prompts import prompt_environment
for package in ("examples.best_of_n_verified", "example_topologies.best_of_n_verified"):
    assert "draft.j2" in prompt_environment(package).list_templates()
'
```

### Command exit codes

- `uv lock --check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check` returns 0
- `uv run --locked --extra dev --python 3.12 mypy` returns 0
- `uv run --locked --extra dev --python 3.12 lint-imports` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `sh -c 'git add -A example_topologies && uv run --locked --extra dev --python 3.12 python scripts/diff_regenerated_records.py --base "$(git write-tree)"'` returns 0
- `uv run --locked --extra dev --python 3.12 pytest -m "not realmodel and not swebench_harness" tests/example_topologies tests/topologies tests/scripts tests/test_structure.py tests/test_guides_import.py tests/test_installed_public_examples.py` returns 0

`diff_regenerated_records.py` reads the records from git by their new path, so the command stages the move first and compares with what is staged.

## observation contract

`tests/example_topologies/test_examples_as_commands.py` runs every example with `python -m example_topologies.<name>`, and by name with `substrate run --topology-module`. `tests/test_installed_public_examples.py` builds the wheel and reads the templates of two of them where it is installed.

## rules

- 5: the old face lists its modules and imports none.
- 9: the package stands in the top layer beside the command line.
- 10: the folder of its tests bears its name.
- 12: there is one version of each example; the old path defines none.

## done criteria

Nothing in substrate names the old path, and `examples/` holds re-exports alone.

## notes

A folder that moves whole moves in one card (`CHUNKS.md`), after the pattern of cards 014 and 061.

`examples/prompts.py` is a function and no re-export. `PackageLoader` looks for a folder `templates/` inside the package it is given, and the old packages have none, so the old name is turned into the new one. Any other package is passed on as it is named. The app passes `"examples.best_of_n_verified"` and `"examples.research_sweep"`.

The seven modules of the old path are those `git grep` finds imported in substrate-ui at `c8944615`: in `launch/builders.py`, `scripts/run_best_of_n_verified.py`, `run_fanout_review.py` and `run_research_sweep.py`, and `tests/orchestration/applications/test_shipped_manifests.py`. Its install script compares the folder `examples/` of the source with the installed one, which still holds.

The structure test does not read `examples/`: it is no package of the target. ruff, the hook and mypy read it. The specs under `docs/specs/` name `examples/` and change in pass 6.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One folder moves whole, one concept.
