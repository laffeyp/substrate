---
id: 995
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 995 — a test of the workspace asks it from outside

*Committed in substrate-ui.*

## scope

Five tests of `backend/workspace/` read or replaced private functions: the cut of a line, the hunks of a decoded file, the scratch index, the snapshot of a watch and its changes. One of them also read the text of a source file. They ask the functions and the routes a caller uses, and watch what git is run with.

## prerequisites

- 627, 628, 629, 631, 633, 645 (change the modules and the tests)
- 944 (the places of the files)
- 961, 965, 971, 972 (change the files)

## context_files

- `../standards/python-form.md`, rules 12 and 21
- `../sdd-kit-3/AGENTS.md`
- `backend/workspace/read.py`, `git.py`, `listing.py`, `routes_read.py`, `routes_write.py`, as cards 627 to 645 leave them
- `tests/support/file_routes.py`, `tests/support/git_commands.py`
- `tests/backend/workspace/test_compare_one_file.py`, `test_file_lines.py`, `test_hunks_any_encoding.py`, `test_workspace_watch.py`, `test_write_temp_hidden.py`, `test_file_routes_watch.py`
- `tests/backend/test_stream_frames.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- What each test asked is asked by a test the notes name. No file outside `tests/` and `scripts/checks/baselines/` changes.

## artifact contract

### Files created

- `tests/support/watch_stream.py`

### Files modified

- the six tests of `tests/backend/workspace/` under `context_files`
- `scripts/checks/baselines/private_imports.json`, `scripts/checks/baselines/names.json`

### Edits

1. **`tests/support/watch_stream.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads the stream of a workspace's watch: its ready event, and each event of changes."""

from __future__ import annotations

import http.client
import json
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any
from urllib.parse import urlparse

Changes = list[dict[str, str]]


@contextmanager
def open_watch(
    base: str, session_id: str, timeout: float = 15.0
) -> Iterator[http.client.HTTPResponse]:
    address = urlparse(base)
    connection = http.client.HTTPConnection(
        str(address.hostname), address.port, timeout=timeout
    )
    try:
        connection.request("GET", f"/api/session/{session_id}/files/watch")
        answer = connection.getresponse()
        with answer:
            yield answer
    finally:
        connection.close()


def read_ready(answer: http.client.HTTPResponse) -> dict[str, Any]:
    assert answer.readline() == b"event: ready\n"
    line = answer.readline()
    assert line.startswith(b"data: ")
    assert answer.readline() == b"\n"
    ready = json.loads(line.removeprefix(b"data: "))
    assert isinstance(ready, dict)
    return ready


def read_changes(
    answer: http.client.HTTPResponse, until: Callable[[Changes], bool]
) -> list[Changes]:
    events: list[Changes] = []
    while not until([change for event in events for change in event]):
        line = answer.readline()
        assert line != b"", "the stream ended"
        if line.startswith(b"data: "):
            events.append(json.loads(line.removeprefix(b"data: "))["changes"])
            assert answer.readline() == b"\n"
    return events
```

2. **`tests/backend/workspace/test_file_routes_watch.py`**. The functions `_open_watch`, `_close_watch`, `_read_ready` and `_read_changes` go, whole. With its imports, new:

```python
from support.watch_stream import open_watch, read_changes, read_ready
```

The first test, whole, with the steps it takes in functions before it. New:

```python
def _change_files(workspace: Path, outside: Path) -> None:
    (workspace / ".git" / "note").write_text("git's own\n")
    (workspace / ".substrate-write-x").write_text("the server's own temporary file\n")
    for name, text, target in (
        ("log", "an ignored file is watched\n", "debug.log"),
        ("new", "new\n", "new.md"),
        ("app", "def main():\n    return 22222\n", CHANGED_FILE),
    ):
        (outside / name).write_text(text)
        (outside / name).rename(workspace / target)
    (workspace / "README.md").unlink()
    (outside / "last").write_text("last\n")
    (outside / "last").rename(workspace / "zz_last.txt")


def _place(change: dict[str, str]) -> tuple[str, str]:
    return change["path"], change["change"]


def test_the_watch_streams_ready_then_the_changes_found_every_half_second(daemon: Daemon) -> None:
    mark = trace_mark()
    with open_watch(daemon.base, daemon.sid) as answer:
        assert answer.status == 200
        assert answer.getheader("Content-Type") == "text/event-stream"
        assert answer.getheader("Cache-Control") == "no-cache"
        assert answer.getheader("X-Accel-Buffering") == "no"
        assert read_ready(answer) == {"files": 12, "truncated": False}
        _change_files(daemon.ws, daemon.ws.parent / "outside")
        events = read_changes(
            answer, lambda seen: any(change["path"] == "zz_last.txt" for change in seen)
        )
    assert sorted(_place(change) for event in events for change in event) == [
        ("README.md", "deleted"),
        ("debug.log", "modified"),
        ("new.md", "created"),
        (CHANGED_FILE, "modified"),
        ("zz_last.txt", "created"),
    ]
    for event in events:
        assert event == sorted(event, key=_place), "each event is sorted by path"
    opened = traced_events(mark, daemon.sid, Signal.FILES_WATCH_OPENED)
    assert opened == [(Signal.FILES_WATCH_OPENED, {"files": 12, "truncated": False})]
    wait_for(
        lambda: bool(traced_events(mark, daemon.sid, Signal.FILES_WATCH_CLOSED)),
        "the watch closed",
    )
    assert traced_events(mark, daemon.sid, Signal.FILES_WATCH_CLOSED) == [
        (Signal.FILES_WATCH_CLOSED, {"change_events": len(events)})
    ]
```

In `test_the_watch_walk_stops_at_20000_files_and_says_so`. Old:

```python
        conn, resp = _open_watch(base, sid, timeout=30.0)
        try:
            assert resp.status == 200
            assert _read_ready(resp) == {"files": 20_000, "truncated": True}
        finally:
            _close_watch(conn, resp)
```

New:

```python
        with open_watch(base, sid, timeout=30.0) as answer:
            assert answer.status == 200
            assert read_ready(answer) == {"files": 20_000, "truncated": True}
```

3. **`tests/backend/workspace/test_workspace_watch.py`**, everything below its description. New:

```python
from __future__ import annotations

import os
from pathlib import Path

import server
from support.file_routes import open_session
from support.serving import call, serving
from support.watch_stream import open_watch, read_changes, read_ready


def _workspace(root: Path) -> Path:
    (root / "src").mkdir(parents=True)
    (root / "src" / "a.py").write_text("x")
    (root / "b.txt").write_text("b")
    os.symlink(root.parent, root / "loop")
    (root / ".git" / "objects").mkdir(parents=True)
    (root / ".git" / "objects" / "ab").write_text("git's own")
    return root


def test_a_watch_gives_what_was_created_modified_and_deleted(
    app: server.App, tmp_path: Path
) -> None:
    root = _workspace(tmp_path / "ws")
    edited = tmp_path / "edited.py"
    edited.write_text("x = 2")
    with serving(app) as base:
        session_id = open_session(base, root, make_repository=False)
        with open_watch(base, session_id) as answer:
            assert read_ready(answer) == {"files": 3, "truncated": False}
            (root / ".git" / "objects" / "cd").write_text("git's own")
            edited.rename(root / "src" / "a.py")
            (root / "b.txt").unlink()
            (root / "src" / "c.py").touch()
            events = read_changes(answer, lambda seen: len(seen) == 3)
    changes = [change for event in events for change in event]
    assert sorted(changes, key=lambda change: change["path"]) == [
        {"path": "b.txt", "change": "deleted"},
        {"path": "src/a.py", "change": "modified"},
        {"path": "src/c.py", "change": "created"},
    ]


def test_the_watch_route_streams_ready_then_changes(app: server.App, tmp_path: Path) -> None:
    workspace = tmp_path / "ws"
    workspace.mkdir()
    (workspace / "a.txt").write_text("a")
    with serving(app) as base:
        session_id = open_session(base, workspace)
        with open_watch(base, session_id) as answer:
            assert answer.status == 200
            assert read_ready(answer) == {"files": 1, "truncated": False}
            (workspace / "new.md").touch()
            events = read_changes(answer, lambda seen: bool(seen))
        assert events == [[{"path": "new.md", "change": "created"}]]
        status, missing = call("GET", base + "/api/session/s_nope/files/watch")
        assert status == 404, missing
```

4. **`tests/backend/workspace/test_write_temp_hidden.py`**, everything below its description. New:

```python
from __future__ import annotations

import os
from pathlib import Path

import pytest
import server
from support.file_routes import Daemon, open_session
from support.serving import serving
from support.watch_stream import open_watch, read_changes, read_ready

from backend.workspace.listing import WRITE_TEMP_PREFIX, workspace_files, workspace_list

KEPT = [".keep", "sub/.keep"]


@pytest.fixture
def root(tmp_path: Path) -> Path:
    root = tmp_path / "ws"
    (root / "sub").mkdir(parents=True)
    for folder in (root, root / "sub"):
        (folder / f"{WRITE_TEMP_PREFIX}x1").write_bytes(b"in flight")
        (folder / ".keep").write_text("kept\n")
    return root


def test_the_listings_skip_a_write_temp_file(root: Path) -> None:
    assert [entry["name"] for entry in workspace_list(root, "")["entries"]] == ["sub", ".keep"]
    assert [entry["name"] for entry in workspace_list(root, "sub")["entries"]] == [".keep"]
    assert workspace_files(root) == (KEPT, False)


def test_the_watch_skips_a_write_temp_file(app: server.App, root: Path) -> None:
    with serving(app) as base:
        session_id = open_session(base, root, make_repository=False)
        with open_watch(base, session_id) as answer:
            assert read_ready(answer) == {"files": 2, "truncated": False}
            for path in [*KEPT, f"{WRITE_TEMP_PREFIX}x1"]:
                (root / path).unlink()
            events = read_changes(answer, lambda seen: len(seen) == 2)
    assert sorted(change["path"] for event in events for change in event) == KEPT


def test_the_write_names_its_temp_file_with_the_prefix(
    daemon: Daemon, monkeypatch: pytest.MonkeyPatch
) -> None:
    replace = os.replace
    replaced: dict[Path, Path] = {}

    def replace_and_note(source: str | Path, target: str | Path) -> None:
        replaced[Path(target)] = Path(source)
        replace(source, target)

    monkeypatch.setattr(os, "replace", replace_and_note)
    status, answer = daemon.put("file?path=README.md", {"text": "changed\n"})

    assert status == 200, answer
    readme = daemon.ws.resolve() / "README.md"
    assert replaced[readme].parent == readme.parent
    assert replaced[readme].name.startswith(WRITE_TEMP_PREFIX)
    assert WRITE_TEMP_PREFIX == ".substrate-write-"
```

5. **`tests/backend/workspace/test_compare_one_file.py`**, in `test_one_file_uses_no_scratch_index`. Old, its arguments as card 971 leaves them:

```python
    def no_scratch(*a: object, **k: object) -> None:
        raise AssertionError("a scratch index was built for one file")

    monkeypatch.setattr(workspace_git, "_scratch_index", no_scratch)
```

New:

```python
    run = subprocess.run

    def run_on_the_real_index(
        command: list[str], **settings: object
    ) -> subprocess.CompletedProcess[Any]:
        assert "GIT_INDEX_FILE" not in str(settings.get("env")), "a scratch index was built for one file"
        return run(command, **settings)

    monkeypatch.setattr(subprocess, "run", run_on_the_real_index)
```

The line goes:

```python
from backend.workspace import git as workspace_git
```

Its imports need `import subprocess` and `from typing import Any`; card 965 may have taken the first out with the copy of `git`.

6. **`tests/backend/workspace/test_hunks_any_encoding.py`**. `_decoded_hunks` leaves the import:

```
perl -pi -e 's/^(from backend\.workspace\.git import ).*_decoded_hunks.*$/$1workspace_hunks/' tests/backend/workspace/test_hunks_any_encoding.py
```

The test `test_a_plain_utf8_file_is_diffed_as_before`, whole. New:

```python
def test_a_plain_utf8_file_is_diffed_as_before(ws: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (ws / "plain.txt").write_text("a\nb\n")
    git(ws, "add", "plain.txt")
    git(ws, "commit", "-q", "-m", "plain")
    (ws / "plain.txt").write_text("a\nB\n")
    (ws / "latin.txt").write_bytes("cañe\r\ncrème\r\n".encode("latin-1"))
    run = subprocess.run
    commands: list[list[str]] = []

    def run_and_note(command: list[str], **settings: object) -> subprocess.CompletedProcess[Any]:
        commands.append(command)
        return run(command, **settings)

    monkeypatch.setattr(subprocess, "run", run_and_note)

    assert _hunks(ws, "plain.txt") == [(2, 1, 2, 1, ["-b", "+B"])]
    assert not any("--no-index" in command for command in commands), "git reads the file itself"
    assert _hunks(ws, "latin.txt") == [(1, 1, 1, 1, ["-café", "+cañe"])]
    assert any("--no-index" in command for command in commands), "git reads two decoded copies"
```

Its imports need `import subprocess` and `from typing import Any`.

7. **`tests/backend/workspace/test_file_lines.py`**. `_whole_characters` leaves the import:

```
perl -pi -e 's/, _whole_characters\b//; s/\b_whole_characters, //' tests/backend/workspace/test_file_lines.py
```

At the end of `test_a_line_sent_in_part_is_cut_on_a_whole_character`, these lines go:

```python
    assert _whole_characters("aé".encode()[:2], "utf-8") == 1
    assert _whole_characters("😀".encode("utf-16-le")[:2], "utf-16-le") == 0
    assert _whole_characters(b"ab\xe9", "latin-1") == 3
```

Below that test, new:

```python
def test_a_line_in_utf16_is_not_cut_between_the_halves_of_a_character(tmp_path: Path) -> None:
    text = "x" * 32_767 + "😀😀\n"
    (tmp_path / "wide.txt").write_bytes(b"\xff\xfe" + text.encode("utf-16-le"))
    line = workspace_lines(tmp_path, "wide.txt", 0, 1)["lines"][0]
    assert line == {"text": "x" * 32_767, "rest": 65_536, "more": 8}


def test_a_line_in_latin1_is_cut_at_the_piece(tmp_path: Path) -> None:
    (tmp_path / "latin.txt").write_bytes(b"\xe9" * (LINE_PIECE + 5) + b"\n")
    line = workspace_lines(tmp_path, "latin.txt", 0, 1)["lines"][0]
    assert line == {"text": "é" * LINE_PIECE, "rest": LINE_PIECE, "more": 5}
```

8. The imports left over, the baselines, the format, the new file known to git:

```
uv run --project . ruff check --select F401 --fix --quiet tests/backend/workspace tests/support/watch_stream.py
perl -ni -e 'print unless m{"substrate-ui/tests/backend/workspace/test_(file_lines|hunks_any_encoding)\.py"}' scripts/checks/baselines/private_imports.json
perl -ni -e 'print unless m{"substrate-ui/tests/backend/workspace/test_workspace_watch\.py"}' scripts/checks/baselines/names.json
uv run --project . ruff format tests/backend/workspace tests/support/watch_stream.py
git add tests/support/watch_stream.py
```

### Content assertions

- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select SLF001,ANN401,F401,F811,F821 tests/backend/workspace tests/support` returns 0
- `sh -c '! git grep -nE "_scratch_index|_decoded_hunks|_whole_characters|_workspace_(snapshot|changes)|routes_write\.__file__" -- tests/backend'`
- Both baselines are JSON: `uv run --project . python -c 'import json, pathlib; [json.loads((pathlib.Path("scripts/checks/baselines") / name).read_text()) for name in ("names.json", "private_imports.json")]'` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `uv run --project . python -m pytest tests/backend/workspace/test_compare_one_file.py tests/backend/workspace/test_file_lines.py tests/backend/workspace/test_hunks_any_encoding.py tests/backend/workspace/test_workspace_watch.py tests/backend/workspace/test_write_temp_hidden.py tests/backend/workspace/test_file_routes_watch.py tests/backend/test_stream_frames.py -q -p no:cacheprovider` returns 0

## observation contract

None; the card changes no behavior of the app. The tests of the watch read the stream of a served app.

## rules

- 12: three tests read the same stream, so its reading stands in `tests/support/`.
- 21: a private function may be cut or joined, and these tests pass as long as the answers stay.

## done criteria

No test of the workspace names a private function of the app.

## notes

Where each thing that was asked is asked now:

| It asked | Now |
| --- | --- |
| `_workspace_snapshot`: the files it holds, links not followed, `.git` left out | `test_a_watch_gives_what_was_created_modified_and_deleted`: three files at the start, and no change for a file under `.git` |
| `_workspace_changes(before, after)` | the same test: the three changes |
| `_workspace_changes(after, after) == []` | `test_a_watch_sends_that_it_is_ready_then_a_change_then_a_ping` of `test_stream_frames.py`: a poll that finds nothing sends no change |
| `_workspace_snapshot(root, max_files=1)` is cut and says so | `test_the_watch_walk_stops_at_20000_files_and_says_so`, at the limit the app has |
| `_workspace_snapshot` skips a temporary file | `test_the_watch_skips_a_write_temp_file` |
| `prefix=WRITE_TEMP_PREFIX` stands in the text of `routes_write.py` | the file a save puts in the target's place bears the prefix |
| `_scratch_index` is not called for one file | git is never given another index |
| `_decoded_hunks(…) is None` for plain UTF-8 | git compares the file itself, and not two decoded copies. The Latin-1 file beside it shows that the copies would be seen |
| `_whole_characters`: UTF-8, UTF-16 and Latin-1 | three lines that are cut where the piece ends. UTF-8 is the line of `é` in the test that stood there |

The files the watch is to find are made by `touch` or renamed into place. A poll between the making and the writing of a file would see two changes, and these see one.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] One kind of change, the private members of the workspace: one concept.
