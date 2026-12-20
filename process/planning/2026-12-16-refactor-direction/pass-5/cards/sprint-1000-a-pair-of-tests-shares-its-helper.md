---
id: 1000
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 1000 — a pair of tests shares its helper

*Committed in substrate-ui.*

## scope

Two tests of a parent session each make the same two sessions, and two tests of the search each list an answer's places the same way. Each helper stands once, beside the two tests that use it. Two more tests use what `tests/support/` has: the one of a save opens its sessions with `open_session`, and the one of the list of sessions reads the trace with `server_trace.py`.

## prerequisites

- 572, 617, 618, 627, 630 (change the tests or what they check)
- 944, 945 (the places of the files)
- 961, 965, 966, 971, 972 (change the tests again)

## context_files

- `../standards/python-form.md`, rules 12 and 14
- `../sdd-kit-3/AGENTS.md`
- `tests/backend/sessions/test_session_composite_cascade_delete.py`, `test_session_composite_cascade_end.py`, `test_server_session_list.py`
- `tests/backend/workspace/test_search_without_git.py`, `test_search_unsaved_buffers.py`, `test_workspace_write.py`
- `tests/support/file_routes.py`, `serving.py`, `server_trace.py`, `record_frames.py`
- `backend/workspace/search.py`, `SearchAnswer`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and every assertion stays.

## artifact contract

### Files created

- `tests/backend/sessions/session_pair.py`
- `tests/backend/workspace/search_places.py`

### Files modified

- the six tests under `context_files`

### Edits

1. **`tests/backend/sessions/session_pair.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Makes a parent session and its child, for a test of what a parent's end or deletion does."""

from __future__ import annotations

import uuid

from topologies.session.session_management.sessions import Sessions
from topologies.session.session_records.run_lineage.run_record import ParentLink


def create_pair(sessions: Sessions, workspace: str) -> tuple[str, str]:
    parent_id = _create(sessions, "builder", workspace, None)
    return parent_id, _create(sessions, "reviewer", workspace, ParentLink(parent_id))


def _create(sessions: Sessions, role: str, workspace: str, parent: ParentLink | None) -> str:
    session_id = f"s_pair_{role}_{uuid.uuid4().hex[:12]}"
    sessions.catalog.create(
        session_id=session_id,
        name=f"{role}-{uuid.uuid4().hex[:6]}",
        driver="deterministic",
        workspace=workspace,
        workspace_shape="flat",
        bundle=None,
        seed="",
        parent=parent,
    )
    return session_id
```

2. **`tests/backend/sessions/test_session_composite_cascade_delete.py`**, everything below its description. New:

```python
from __future__ import annotations

from pathlib import Path

import server
from session_pair import create_pair
from support.serving import call_raw, post_accepted


def test_delete_parent_cascades_to_child_and_preserves_records(
    app: server.App, base_and_store: tuple[str, Path]
) -> None:
    url, store = base_and_store
    pair = create_pair(app.sessions, str(store / "ws"))
    for session_id in pair:
        post_accepted(f"{url}/api/session/{session_id}/turn", {"text": "seed"})
    records = [Path(app.sessions.catalog.get(session_id).record_root) for session_id in pair]

    parent_id, _child_id = pair
    status, answer = call_raw("DELETE", f"{url}/api/session/{parent_id}", timeout=15)
    assert status == 204, answer

    for session_id, record in zip(pair, records, strict=True):
        assert app.sessions.catalog.get(session_id) is None
        assert record.is_dir()
```

3. **`tests/backend/sessions/test_session_composite_cascade_end.py`**. The function `_create_pair` goes, whole. With its imports, new:

```python
from session_pair import create_pair
```

Its two calls follow:

```
perl -pi -e 's/\b_create_pair\(app\.sessions\)/create_pair(app.sessions, scratch_ws("pair-composite-test"))/' tests/backend/sessions/test_session_composite_cascade_end.py
```

4. **`tests/backend/workspace/search_places.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists where a search found something, each place as `path:line`."""

from __future__ import annotations

from backend.workspace.search import SearchAnswer


def found_places(answer: SearchAnswer) -> list[str]:
    return [f"{file['path']}:{line['line']}" for file in answer["files"] for line in file["lines"]]
```

**`tests/backend/workspace/test_search_without_git.py`** and **`tests/backend/workspace/test_search_unsaved_buffers.py`**. In both the function `rows` goes, whole. With the imports of both, new:

```python
from search_places import found_places
```

Its calls follow:

```
perl -pi -e 's/\brows\(/found_places(/g' tests/backend/workspace/test_search_without_git.py tests/backend/workspace/test_search_unsaved_buffers.py
```

5. **`tests/backend/workspace/test_workspace_write.py`**, the function `_session`, whole. New:

```python
def _session_with_a_turn(base: str, workspace: Path) -> str:
    session_id = open_session(base, workspace)
    status, answer = call("POST", base + f"/api/session/{session_id}/turn", {"text": "hello"})
    assert status == 200, answer
    return session_id
```

With its imports, new, where `file_routes` is not imported yet; else the name joins that line:

```python
from support.file_routes import open_session
```

Its calls follow:

```
perl -pi -e 's/\b_session\(base, ws, turn=False\)/open_session(base, ws)/; s/\b_session\(base, ws\)/_session_with_a_turn(base, ws)/' tests/backend/workspace/test_workspace_write.py
```

6. **`tests/backend/sessions/test_server_session_list.py`**, everything below its description. New:

```python
from __future__ import annotations

import json
import re
from typing import Any

import server
from signals_gen import Signal
from support.server_trace import trace_mark, trace_records
from support.serving import call, scratch_ws


def _listed(base: str) -> dict[str, Any]:
    status, answer = call("GET", base + "/api/session", timeout=15)
    assert status < 400, (status, answer)
    assert isinstance(answer, dict)
    return answer


def _create(app: server.App, session_id: str, name: str) -> None:
    app.sessions.catalog.create(
        session_id=session_id,
        name=name,
        driver="deterministic",
        workspace=scratch_ws("w"),
        workspace_shape="flat",
        bundle=None,
        seed="x",
    )


def test_empty_registry_returns_empty_buckets(base: str) -> None:
    assert _listed(base) == {"live": [], "parked": [], "ended": [], "interrupted": []}


def test_running_session_lands_in_live_bucket(app: server.App, base: str) -> None:
    _create(app, "s_A", "a")
    listed = _listed(base)
    assert len(listed["live"]) == 1
    entry = listed["live"][0]
    assert entry["session_id"] == "s_A"
    assert entry["name"] == "a"
    assert entry["driver"] == "deterministic"
    assert entry["workspace_shape"] == "flat"
    assert entry["record"].endswith("/record")
    assert listed["parked"] == []
    assert listed["ended"] == []


def test_manifests_bucket_by_status(app: server.App, base: str) -> None:
    for session_id, name, status in (
        ("s_P", "parked-one", "parked"),
        ("s_E", "ended-one", "ended"),
        ("s_I", "torn-one", "interrupted"),
    ):
        _create(app, session_id, name)
        app.sessions.catalog.update(session_id, status=status)
    listed = _listed(base)
    assert [entry["session_id"] for entry in listed["parked"]] == ["s_P"]
    assert [entry["session_id"] for entry in listed["ended"]] == ["s_E"]
    assert [entry["session_id"] for entry in listed["interrupted"]] == ["s_I"]
    assert listed["live"] == []


def test_response_carries_created_at_timestamp(app: server.App, base: str) -> None:
    _create(app, "s_T", "timed")
    created_at = _listed(base)["live"][0]["created_at"]
    assert isinstance(created_at, (int, float))
    assert created_at > 0


def test_by_workspace_without_path_is_refused_by_its_function(base: str) -> None:
    mark = trace_mark()
    status, answer = call("GET", base + "/api/sessions/by-workspace", timeout=15)
    assert status == 400
    assert "path=<workspace> required" in json.dumps(answer)
    refused = [
        record["payload"] for record in trace_records(mark) if record["name"] == Signal.API_REFUSED
    ]
    assert len(refused) == 1
    assert re.fullmatch(r"sessions_by_workspace:\d+", refused[0]["cause"])
```

7. The imports left over, the baselines, the format, the new files known to git:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/sessions tests/backend/workspace
perl -ni -e 'print unless m{"substrate-ui/tests/backend/sessions/test_(server_session_list|session_composite_cascade_delete)\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/backend/sessions tests/backend/workspace
git add tests/backend/sessions tests/backend/workspace
```

### Content assertions

- `test "$(git grep -nE 'def (_create_pair|create_pair|rows|found_places)\(' -- tests/backend | wc -l)" -eq 2`
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select ANN401,SLF001,FBT001,FBT002,F401,F811,F821,N806 tests/backend/sessions/session_pair.py tests/backend/sessions/test_session_composite_cascade_delete.py tests/backend/sessions/test_session_composite_cascade_end.py tests/backend/sessions/test_server_session_list.py tests/backend/workspace/search_places.py tests/backend/workspace/test_workspace_write.py` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python -m pytest tests/backend/sessions/test_session_composite_cascade_delete.py tests/backend/sessions/test_session_composite_cascade_end.py tests/backend/sessions/test_server_session_list.py tests/backend/workspace/test_search_without_git.py tests/backend/workspace/test_search_unsaved_buffers.py tests/backend/workspace/test_workspace_write.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app.

## rules

- 12: each helper stands once. Where `tests/support/` has it, that one is used.
- 14: a helper that did two things by a flag is two functions, and one of them stood already.

## done criteria

No two of these tests write the same helper.

## notes

A module beside two tests is found by its name, as `served_daemon.py` is in `tests/command_line/`.

The workspace of the pair stays what each test gave: a folder in the store, and a folder of the home.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies of a helper that go to one home: one concept.
