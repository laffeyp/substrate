---
id: 969
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 969 — a live test asks for its model in one place

*Committed in substrate-ui.*

## scope

`require_models`, in `tests/support/live_models.py`, asks the local Ollama which models it has, and skips the test when it gives no answer or lacks one that the test names. Thirteen test files each hold a copy of that question, and call this one instead.

## prerequisites

- 941–957 (the places of the files)
- 961 (the imports stand at the top)
- 965 (changes six of the files)

## context_files

- `../standards/python-form.md`, rules 7, 12 and 19
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "Helpers"
- `tests/topologies/session/test_sandboxed_tool_execution_real_model.py`
- `tests/topologies/session/child_session_delegation/test_delegate_standing_real_model.py`
- `tests/topologies/session/model_drivers/test_context_tokens_lookup_real_model.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name.
- A test is skipped when it was skipped: Ollama is out of reach for any reason, or a model the test names is absent.
- The question waits four seconds, as it did.

## artifact contract

### Files created

- `tests/support/live_models.py`

### Files modified

- by the program: the eight files with a function `_require_model`, and the two tests of `tests/topologies/session/` that ask in their own body, `test_background_bash_real_model.py` and `test_background_notice_real_model.py`
- by hand: the three files named under `context_files`

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. **`tests/support/live_models.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Skips a test with a live model when the local Ollama is out of reach or lacks the model."""

from __future__ import annotations

import httpx
import pytest

OLLAMA_MODELS = "http://localhost:11434/v1/models"


def require_models(*names: str) -> None:
    try:
        listed = httpx.get(OLLAMA_MODELS, timeout=4).raise_for_status().json()["data"]
    except (httpx.HTTPError, ValueError, KeyError) as error:
        pytest.skip(f"Ollama not reachable ({type(error).__name__})")
    absent = sorted(set(names) - {model["id"] for model in listed or ()})
    if absent:
        pytest.skip(f"model absent: {', '.join(absent)}")
```

2. The ten files the program changes. It is run once and not kept:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

IMPORT = "from support.live_models import require_models\n"


def question(body):
    for index, (ask, check) in enumerate(zip(body, body[1:], strict=False)):
        if isinstance(ask, ast.Try) and "Ollama not reachable" in ast.unparse(ask):
            assert isinstance(check, ast.If) and isinstance(check.test, ast.Compare)
            return index, ask, check, ast.unparse(check.test.left)
    return None


def rewritten(text):
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    cuts, calls = [], {}
    for function in ast.walk(tree):
        if not isinstance(function, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        if (found := question(function.body)) is None:
            continue
        _, ask, check, model = found
        call = f"require_models({model})"
        if len(function.body) == 2:
            assert function.name == "_require_model", function.name
            cuts.append((function.lineno, function.end_lineno, ""))
            calls["_require_model()"] = call
        else:
            cuts.append((ask.lineno, check.end_lineno, f"{' ' * ask.col_offset}{call}\n"))
    assert len(cuts) == 1, cuts
    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom))]
    for first, last, new in [*cuts, (imports[-1].end_lineno + 1, imports[-1].end_lineno, IMPORT)]:
        if first > last:
            lines[last:last] = [new]
        else:
            lines[first - 1 : last] = [new] if new else []
    text = "".join(lines)
    for old, new in calls.items():
        text = text.replace(old, new)
    return text


BY_HAND = (
    "test_sandboxed_tool_execution_real_model.py",
    "test_delegate_standing_real_model.py",
    "test_context_tokens_lookup_real_model.py",
)
found = subprocess.run(
    ["git", "grep", "-l", "Ollama not reachable", "--", "tests/*.py"],
    capture_output=True,
    text=True,
    check=True,
)
paths = [p for p in map(Path, found.stdout.splitlines()) if p.name.startswith("test_") and p.name not in BY_HAND]
assert len(paths) == 10, paths
for path in paths:
    path.write_text(rewritten(path.read_text(encoding="utf-8")), encoding="utf-8")
PY
```

3. **`test_sandboxed_tool_execution_real_model.py`**. With its imports, new:

```python
from support.live_models import require_models
```

In `_require`. Old:

```python
    try:
        ids = {m["id"] for m in httpx.get(_OLLAMA_V1 + "/models", timeout=4).json().get("data", [])}
    except Exception as exc:  # noqa: BLE001 — any unreachability is a SKIP
        pytest.skip(f"exec-tool skipped — Ollama not reachable ({type(exc).__name__})")
    if _DRIVER not in ids:
        pytest.skip(f"exec-tool skipped — model absent: {_DRIVER}")
```

New:

```python
    require_models(_DRIVER)
```

4. **`test_delegate_standing_real_model.py`**. With its imports, the same new line. The function `_require_models` goes, and its call. Old:

```python
    _require_models()
```

New:

```python
    require_models(_REVIEWER_DRIVER, _PARENT_DRIVER)
```

5. **`test_context_tokens_lookup_real_model.py`**. With its imports, the same new line. The function `_require` goes. Its three calls take the new name:

```
perl -pi -e 's/^(\s+)_require\((_\w+)\)$/$1require_models($2)/' tests/topologies/session/model_drivers/test_context_tokens_lookup_real_model.py
```

6. The addresses nothing reads any more, the imports, the format:

```
CHANGED=$(mktemp)
git diff --name-only -z -- tests > "$CHANGED"
xargs -0 perl -ni -e 'print unless m{^_OLLAMA_V1 = "http://localhost:11434/v1"$}' < "$CHANGED"
xargs -0 uv run --project . ruff check --select F401 --fix --quiet < "$CHANGED"
xargs -0 uv run --project . ruff format < "$CHANGED"
rm "$CHANGED"
git add -A tests
```

### Content assertions

- `test "$(git grep -lE 'Ollama not reachable|_OLLAMA_V1' -- 'tests/*.py')" = "tests/support/live_models.py"`
- `test "$(git grep -l 'import require_models' -- 'tests/*.py' | wc -l)" -eq 13`
- No coroutine of a test waits on a blocking request: `uv run --project . ruff check --isolated --select ASYNC210,F821,F401 tests` returns 0
- The question is answered where no Ollama listens, by a skip:

```
uv run --project . python - <<'PY'
import sys

import pytest

sys.path.insert(0, "tests")
from support import live_models

live_models.OLLAMA_MODELS = "http://127.0.0.1:9/v1/models"
with pytest.raises(pytest.skip.Exception, match="not reachable"):
    live_models.require_models("any")
PY
```

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `sh -c 'git grep -lz "import require_models" -- "tests/*.py" | xargs -0 uv run --project . python -m pytest --collect-only -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The tests with a live model are collected here and run at the close of the pass, with `RUNBOOK.md`'s commands.

## rules

- 7, 12: one helper that several folders share, in the module named for what it holds.
- 19: it catches what a request and its answer can raise: `httpx.HTTPError`, a body that is no JSON, and one without its list.

## done criteria

The words "Ollama not reachable" stand in one file of the tests.

## notes

Differences:

- Four copies asked `/api/tags`, and nine `/v1/models`. Both name each model by its tag.
- The reason of a skip no longer begins with the name of the suite. pytest prints the file beside it.
- An answer with an error status is a skip with that status. Before, the missing key said so.

`ASYNC210` named two of the copies, because they asked inside a coroutine. The question is asked before the test has started anything, so nothing waits on the loop meanwhile.

`test_context_tokens_lookup_real_model.py` keeps its own request to `/api/show`: it is what that file compares with.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Thirteen copies that go to one home: one concept.
