---
id: 580
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 580 — the folders used lately are read in one place

*Committed in substrate-ui.*

## scope

In `topologies/session/workspace_access/recent_workspaces.py` the file of recent folders is read by one function, which passes over what is damaged. `remember_workspace` and `recent_workspaces`, of complexity 11 and 18, put the rows in order and ask that function. The file keeps its format and the list its rows and their order.

## prerequisites

- 552 (the face leaves out the function that bears the name of the module)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `topologies/session/workspace_access/recent_workspaces.py`
- `daemon/sessions/routes_catalog.py`, `session_rows`
- `tests/test_workspace_temp_paths_093c.py`, `tests/test_workspaces_route.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- A file that is missing, cannot be read, is no JSON or holds no list reads as no row, and the next folder remembered writes it whole again.
- A row with no shape is given one when the file is written, and is not shown until then.
- The list holds the stored folders, then those of the sessions, then the folder of the sessions when one of them has its own, then the sandbox.
- A folder that is gone is not shown; the last two are shown whether or not they are there.
- No relative folder is shown, the last two among them when `SUBSTRATE_HOME` is relative.

## artifact contract

### Files created

- `tests/orchestration/workspace/test_recent_workspaces.py`

### Files modified

- `topologies/session/workspace_access/recent_workspaces.py`
- `scripts/complexity_baseline.json`, two entries go

### Edits

1. **`tests/orchestration/workspace/test_recent_workspaces.py`**, new. It is written and run first, on the code as it stands, where every test passes:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests of the folders used lately: what their file may hold, and the order they are shown in."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from topologies.session.workspace_access.recent_workspaces import (
    recent_workspaces,
    remember_workspace,
)

SHOWN = str(Path(__file__).resolve().parent)
ALSO_SHOWN = str(Path(__file__).resolve().parents[1])


@pytest.fixture
def home(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setenv("SUBSTRATE_HOME", str(tmp_path))
    return tmp_path


def _stored(home: Path) -> list[dict[str, str]]:
    held = json.loads((home / "recent-workspaces.json").read_text(encoding="utf-8"))
    assert isinstance(held, list)
    return held


@pytest.mark.parametrize("held", [b"{broken", b"{}", b"", b'["\xff"]', b"[" * 100_000])
def test_a_damaged_file_shows_no_folder_and_is_written_whole_again(home: Path, held: bytes) -> None:
    (home / "recent-workspaces.json").write_bytes(held)

    assert [row["shape"] for row in recent_workspaces([])] == ["sandbox"]

    remember_workspace("/Users/someone/project")
    assert _stored(home) == [{"path": "/Users/someone/project", "shape": "path"}]


def test_a_folder_remembered_again_comes_first_and_stands_once(home: Path) -> None:
    rows = [{"path": "/Users/a/"}, 7, {"path": 3}, {"path": "/Users/b", "shape": "worktree"}]
    (home / "recent-workspaces.json").write_text(json.dumps(rows), encoding="utf-8")

    remember_workspace("/Users/b")

    assert _stored(home) == [
        {"path": "/Users/b", "shape": "path"},
        {"path": "/Users/a", "shape": "path"},
    ]


def test_sixty_four_folders_are_kept(home: Path) -> None:
    for number in range(70):
        remember_workspace(f"/Users/someone/{number}")

    assert [row["path"] for row in _stored(home)][::63] == ["/Users/someone/69", "/Users/someone/6"]


def test_stored_folders_come_before_those_of_the_sessions(home: Path) -> None:
    stored = [
        {"path": SHOWN, "shape": "path"},
        {"path": ALSO_SHOWN},
        {"path": "/Users/gone", "shape": "path"},
    ]
    (home / "recent-workspaces.json").write_text(json.dumps(stored), encoding="utf-8")
    sessions = [
        {"workspace": f"{SHOWN}/", "workspace_shape": "flat"},
        {"workspace": ""},
        {"workspace": "/Users/x/.substrate/sessions/s_1/work", "workspace_shape": "flat"},
        {"workspace": ALSO_SHOWN, "workspace_shape": "flat"},
    ]

    assert recent_workspaces(sessions) == [
        {"path": SHOWN, "shape": "path"},
        {"path": ALSO_SHOWN, "shape": "flat"},
        {"path": str(home / "sessions"), "shape": "per-session-sandboxes"},
        {"path": str(home / "sandbox"), "shape": "sandbox"},
    ]


def test_no_folder_of_a_relative_home_is_shown(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SUBSTRATE_HOME", "relative-home")
    sessions = [{"workspace": "/Users/x/.substrate/sessions/s_1/work", "workspace_shape": "flat"}]

    assert recent_workspaces(sessions) == []
```

2. **`recent_workspaces.py`**, the functions `remember_workspace` and `recent_workspaces`, to the end of the file. New:

```python
def _file() -> Path:
    return substrate_home() / "recent-workspaces.json"


def _stored_rows() -> list[dict[str, Any]]:
    try:
        held = msgspec.json.decode(_file().read_bytes())
    except (OSError, ValueError, RecursionError):
        return []
    if not isinstance(held, list):
        return []
    return [row for row in held if isinstance(row, dict) and isinstance(row.get("path"), str)]


def remember_workspace(path: str) -> None:
    canonical = canonical_workspace(path)
    if not os.path.isabs(canonical):
        return
    if is_per_session_sandbox(canonical) or _is_temp_workspace(canonical):
        return
    shapes = {canonical: _classify_workspace_shape(canonical)}
    for row in _stored_rows():
        stored = canonical_workspace(row["path"])
        if stored not in shapes:
            shapes[stored] = row.get("shape") or _classify_workspace_shape(stored)
    rows = [{"path": stored, "shape": shape} for stored, shape in shapes.items()]
    with contextlib.suppress(OSError):
        _file().parent.mkdir(parents=True, exist_ok=True)
        _file().write_bytes(msgspec.json.encode(rows[:_RECENT_WORKSPACES_MAX]))


def _add_folder(shapes: dict[str, str], path: str, shape: str) -> None:
    canonical = canonical_workspace(path)
    if canonical in shapes or not os.path.isabs(canonical) or _is_temp_workspace(canonical):
        return
    if os.path.isdir(canonical):
        shapes[canonical] = shape


def _add_state_folder(shapes: dict[str, str], folder: Path, shape: str) -> None:
    canonical = canonical_workspace(str(folder))
    if os.path.isabs(canonical):
        shapes.setdefault(canonical, shape)


def recent_workspaces(session_rows: Iterable[dict[str, Any]]) -> list[dict[str, str]]:
    shapes: dict[str, str] = {}
    for row in _stored_rows():
        if isinstance(row.get("shape"), str):
            _add_folder(shapes, row["path"], row["shape"])
    one_has_its_own = False
    for row in session_rows:
        workspace = canonical_workspace(row.get("workspace") or "")
        if is_per_session_sandbox(workspace):
            one_has_its_own = True
        elif workspace:
            shape = row.get("workspace_shape", _classify_workspace_shape(workspace))
            _add_folder(shapes, workspace, shape or "path")
    if one_has_its_own:
        _add_state_folder(shapes, state_folders.sessions_base(), "per-session-sandboxes")
    _add_state_folder(shapes, substrate_home() / "sandbox", "sandbox")
    return [{"path": path, "shape": shape} for path, shape in shapes.items()]
```

3. `canonical_workspace` and `is_per_session_sandbox`. Old:

```python
    if not isinstance(path, str) or not path:
        return path
```

New:

```python
    if not path:
        return path
```

Old:

```python
    return isinstance(path, str) and bool(_PER_SESSION_SANDBOX_RE.search(path))
```

New:

```python
    return bool(_PER_SESSION_SANDBOX_RE.search(path))
```

4. Its imports. Old:

```python
import os
import re
import tempfile
```

New:

```python
import contextlib
import os
import re
import tempfile
```

5. `uv run --project . ruff format` on the two files, then `uv run --project . python scripts/check_complexity.py --prune`. The entries of `recent_workspaces` and `remember_workspace` go, and no other.

### Content assertions

- `sh -c '! grep -nE "BLE001|S110|isinstance\(path" topologies/session/workspace_access/recent_workspaces.py'`
- `sh -c '! grep -n "recent_workspaces.py" scripts/complexity_baseline.json'`

### Command exit codes

- `uv run --project . ruff check topologies/session/workspace_access/recent_workspaces.py tests/orchestration/workspace/test_recent_workspaces.py` returns 0
- `uv run --project . ruff format --check topologies/session/workspace_access/recent_workspaces.py tests/orchestration/workspace/test_recent_workspaces.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,BLE001,S110 topologies/session/workspace_access` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check topologies/session/workspace_access/recent_workspaces.py tests/orchestration/workspace/test_recent_workspaces.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/workspace tests/test_workspace_temp_paths_093c.py tests/test_workspaces_route.py tests/test_server_session_list.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The new test reads five damaged files, an order, a cap and a row without a shape, on the old code and on the new. `test_workspaces_route.py` reads the list from a served daemon.

## rules

- 12: a dict keeps the order its keys came in, so the list of keys beside it is gone.
- 14: each function is under the complexity limit, and reading the file is one of them.
- 16: the two routes that hand a path over have checked that it is a string.
- 19: the errors a damaged file raises are named: no file, no JSON, no text, or too deep.

## done criteria

The file is opened in one place, and no line of the module catches every error.

## notes

The writer saw in a probe what msgspec raises: `DecodeError` and `UnicodeDecodeError`, both `ValueError`, and `RecursionError` for a list too deep.

The folder of the sessions, and the sandbox, stand under the home of substrate. A folder under it never counts as temporary, so that is not asked of them. The home is what `SUBSTRATE_HOME` says, and that may be relative, so `_add_state_folder` asks whether each is absolute, as today.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module, its test and its baseline, one concept.
