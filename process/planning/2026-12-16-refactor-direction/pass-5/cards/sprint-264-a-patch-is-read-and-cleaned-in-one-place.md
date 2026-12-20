---
id: 264
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 264 — a patch is read and cleaned in one place

## scope

`workspace.py` and `select_regression.py` take the files a patch touches from `utils.py`. `workspace.py` gains two functions the next cards use: `staged_diff`, the whole diff of a checkout, and `without_graded_tests`, a patch without the files its graded tests change.

## prerequisites

- 262 (writes the tests of `workspace.py`)
- 263 (writes `touched_files`)

## context_files

- `../standards/python-form.md`, rules 12 and 14
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/utils.py`
- `research/swebench/workspace.py`
- `research/swebench/solver/select_regression.py`
- `research/tests/swebench/test_assay_swebench_workspace.py`, `research/tests/swebench/solver/test_swebench_select_regression.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `is_test_file`, `graded_test_files`, `filter_diff`, `workspace_diff` and `host_clone` keep their parameters and what they give, and so does every function of `select_regression.py`.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/workspace.py`
- `research/swebench/solver/select_regression.py`

### Edits

1. **`research/swebench/workspace.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Clones a repo at a base commit and turns edits to it into a patch without test files."""

from __future__ import annotations

import re
import subprocess
import tempfile

from research.swebench.utils import touched_files

_TEST_FILE = re.compile(r"(^|/)(test_[^/]*\.py|[^/]*_test\.py|tests?\.py|conftest\.py)$")
_OLD_NAME = r'(?:a/(\S+)|"a/(.+?)")'
_NEW_NAME = r'(?:b/(\S+)|"b/(.+?)")'
_HEADER = re.compile(rf"^diff --git {_OLD_NAME} {_NEW_NAME}$")


def is_test_file(path: str) -> bool:
    return _TEST_FILE.search(path) is not None


def graded_test_files(test_patch: str) -> set[str]:
    return touched_files(test_patch)


def without_graded_tests(patch: str, test_patch: str) -> str:
    return filter_diff(patch, drop_files=frozenset(graded_test_files(test_patch)))


def filter_diff(diff: str, *, drop_files: frozenset[str] = frozenset()) -> str:
    if not diff.strip():
        return diff
    kept: list[str] = []
    is_kept = True
    for line in diff.splitlines(keepends=True):
        if line.startswith("diff --git "):
            path = _new_name(line)
            is_kept = path is not None and path not in drop_files and not is_test_file(path)
        if is_kept:
            kept.append(line)
    return "".join(kept)


def staged_diff(repo_dir: str, *, base_reference: str = "HEAD") -> str:
    subprocess.run(["git", "-C", repo_dir, "add", "-A"], capture_output=True, check=False)
    return subprocess.run(
        ["git", "-C", repo_dir, "diff", "--cached", base_reference],
        capture_output=True,
        text=True,
        check=False,
    ).stdout


def workspace_diff(
    repo_dir: str, *, base_ref: str = "HEAD", drop_files: frozenset[str] = frozenset()
) -> str:
    return filter_diff(staged_diff(repo_dir, base_reference=base_ref), drop_files=drop_files)


def host_clone(source: str, base_commit: str) -> str:
    clone = tempfile.mkdtemp(prefix="swe-ws-")
    subprocess.run(["git", "clone", "--quiet", source, clone], check=True)
    subprocess.run(["git", "-C", clone, "checkout", "--quiet", base_commit], check=True)
    subprocess.run(
        ["git", "-C", clone, "remote", "remove", "origin"], capture_output=True, check=False
    )
    return clone


def _new_name(header: str) -> str | None:
    names = _HEADER.match(header.rstrip("\n"))
    return None if names is None else names.group(3) or names.group(4)


__all__ = [
    "is_test_file",
    "graded_test_files",
    "without_graded_tests",
    "filter_diff",
    "staged_diff",
    "workspace_diff",
    "host_clone",
]
```

2. **`research/swebench/solver/select_regression.py`**. Old:

```python
import os
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from research.swebench.solver.docker_test_runner import build_regression_command
```

New:

```python
import os
from collections import Counter
from collections.abc import Callable, Mapping
from typing import Any, NamedTuple

from research.swebench.solver.docker_test_runner import build_regression_command
from research.swebench.utils import touched_files
```

Old:

```python
    mods = list(test_modules)
    if not mods:
        return []
    counts: dict[str, int] = {}
    for p in mods:
        counts[p.split("/")[0]] = counts.get(p.split("/")[0], 0) + 1
    top = max(sorted(counts), key=lambda k: counts[k])
    return sorted(p for p in mods if p.split("/")[0] == top)
```

New:

```python
    if not test_modules:
        return []
    modules_in = Counter(path.split("/")[0] for path in test_modules)
    largest = max(sorted(modules_in), key=modules_in.__getitem__)
    return sorted(path for path in test_modules if path.split("/")[0] == largest)
```

Old:

```python
def patch_touched_files(model_patch: str) -> set[str]:
    out: set[str] = set()
    for ln in model_patch.splitlines():
        for prefix in ("--- a/", "+++ b/"):
            if ln.startswith(prefix):
                path = ln[len(prefix) :].strip()
                if path and path != "dev/null":
                    out.add(path)
    return out
```

New:

```python
def patch_touched_files(model_patch: str) -> set[str]:
    return touched_files(model_patch)
```

### Content assertions

- `sh -c 'test "$(git grep -nF "\"--- a/\"" -- research/swebench | wc -l)" -eq 1'`
- `grep -q "def without_graded_tests" research/swebench/workspace.py`
- `sh -c 'test "$(grep -c "base_ref: str" research/swebench/workspace.py)" -eq 1'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/workspace.py research/swebench/solver/select_regression.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

None; the card changes no behavior.

## rules

- 12: the files of a patch are read once, in `utils.py`. `Counter` counts, where a dict was filled by hand.
- 14: the diff of a checkout, and the part of it that is kept, are two functions.

## done criteria

One function reads the files a patch touches.

## notes

`graded_test_files` and `patch_touched_files` stay, each with its own name: one is asked of the benchmark's patch, the other of a model's. Scripts and tests import them.

`staged_diff` serves the applier in card 266, which runs the same two commands today. Its parameter is `base_reference`, and not `base_ref` as in `workspace_diff`: the app's `scripts/baselines/names.json` allows this file one abbreviated name, and its hook refuses a second.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Two modules, one concept.
