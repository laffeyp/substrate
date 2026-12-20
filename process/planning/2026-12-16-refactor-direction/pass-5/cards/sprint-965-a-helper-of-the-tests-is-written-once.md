---
id: 965
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 965 — a helper of the tests is written once

*Committed in substrate-ui.*

## scope

Each helper that three or more test files write again, word for word but for its names, stands once: in `tests/support/`, or, when it is a fixture, in the `conftest.py` of the folder whose tests take it. Two helpers with two copies go too, because `tests/support/` holds them already.

## prerequisites

- 617, 618 (the fixture `app` comes with its sessions)
- 941–957 (the places of the files)
- 961, 962 (the imports stand at the top; `session_turns.py` resumes through the input)

## context_files

- `../standards/python-form.md`, rules 7 and 12
- `../sdd-kit-3/AGENTS.md`
- `../substrate/process/planning/2026-12-16-refactor-direction/pass-5/DECK-app-tests-repeated.md`, "Helpers"
- `tests/support/serving.py`, `tests/support/file_routes.py`, `tests/support/reread.py`, `tests/support/record_frames.py`, `tests/support/session_turns.py`, `tests/support/tool_argument_calls.py`
- `tests/backend/sessions/test_language_in_child.py`, `tests/backend/sessions/test_language_route.py`, `tests/backend/sessions/test_session_language_single_flight.py`
- `tests/conftest.py`, `tests/topologies/session/model_drivers/conftest.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- pytest collects the same tests, by name, and no assertion of a test changes.
- A copy goes only when its syntax tree equals one of the forms the program holds, with its own names for arguments and locals set aside. A copy that differs in anything else, a time limit or a key, stays.
- Each call gives what it gave, to a function that does what the copy did.
- Every test of the three files of the language view still starts with its view worked out in a child, before any fixture of its own is made.

## artifact contract

### Files created

- `tests/support/server_trace.py`, `tests/support/git_commands.py`, `tests/backend/conftest.py`, `tests/backend/sessions/conftest.py`

### Files modified

- by hand: `tests/support/serving.py`, `file_routes.py`, `reread.py`, `record_frames.py`, `session_turns.py`; `tests/topologies/session/model_drivers/conftest.py`
- by the command of step 11: the three tests of the language view
- by the program: the test files that hold a copy, listed in the deck under "Helpers"

### Edits

Run from the root of the repository, in one `bash` shell, in this order.

1. The names of the tests, before anything changes:

```
uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n 's/^tests[^:]*\.py:://p' | sort > "${TMPDIR:-/tmp}/tests-before-965.txt"
test -s "${TMPDIR:-/tmp}/tests-before-965.txt"
```

2. **`tests/support/server_trace.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads what the server has written to its trace since a test took a mark."""

from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from signals_gen import Signal

TRACE = Path(os.environ["SUBSTRATE_TRACE_DIR"]) / "server.jsonl"


def trace_mark() -> int:
    return len(TRACE.read_text().splitlines()) if TRACE.exists() else 0


def trace_records(mark: int) -> list[dict[str, Any]]:
    if not TRACE.exists():
        return []
    return [json.loads(line) for line in TRACE.read_text().splitlines()[mark:]]


def traced_refusals(mark: int) -> list[tuple[str, int]]:
    return [
        (record["payload"]["area"], record["payload"]["status"])
        for record in trace_records(mark)
        if record["name"] == Signal.API_REFUSED
    ]
```

3. **`tests/support/git_commands.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs git in a repository a test has made, and gives back what it printed."""

from __future__ import annotations

import subprocess
from pathlib import Path


def git(root: Path, *arguments: str) -> str:
    return subprocess.run(
        ["git", "-C", str(root), *arguments], capture_output=True, text=True, check=True
    ).stdout


def git_value(root: Path, *arguments: str) -> str:
    return git(root, *arguments).strip()
```

4. **`tests/backend/conftest.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The test's app behind a server of its own, by the server's address."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import server
from support.serving import serving


@pytest.fixture
def base(app: server.App) -> Iterator[str]:
    with serving(app) as address:
        yield address


@pytest.fixture
def base_and_store(app: server.App, base: str) -> tuple[str, Path]:
    return base, app.sessions.base
```

5. **`tests/topologies/session/model_drivers/conftest.py`**. Below `import pytest`, with the other imports, new:

```python
from topologies.session.model_drivers.context_window import DriverContextCache
```

At its end, new:

```python


@pytest.fixture
def cache() -> DriverContextCache:
    return DriverContextCache()
```

6. **`tests/support/serving.py`**. Below `call`, new:

```python


def post(url: str, body: object = None, timeout: float = 30) -> tuple[int, Any]:
    return call("POST", url, body, timeout=timeout)


def post_accepted(url: str, body: object = None) -> tuple[int, Any]:
    status, answer = post(url, body)
    assert status < 400, (status, answer)
    return status, answer


def create_session(base: str, workspace: Path, name: str | None = None) -> str:
    _status, made = post(
        base + "/api/session",
        {"driver": "deterministic", "name": name, "workspace": str(workspace)},
    )
    return str(made["session_id"])
```

7. **`tests/support/record_frames.py`**. Its docstring. Old:

```python
"""Builds one frame of a run record, for a test that writes a record without a run."""
```

New:

```python
"""The frames of a run record: built for a test that has no run, read back, and chosen by kind."""
```

Its imports. Old:

```python
from substrate import Event
from substrate.record.framing import frame
```

New:

```python
from pathlib import Path
from typing import Any

from substrate import Event, read_record
from substrate.record.framing import frame
```

At its end, new:

```python


def frame_fields(seq: int, kind: str, **payload: object) -> dict[str, Any]:
    return {"seq": seq, "kind": kind, "payload": payload}


def read_frames(record_root: Path) -> list[dict[str, Any]]:
    return list(read_record(record_root))


def frames_of_kind(frames: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [recorded for recorded in frames if recorded["kind"] == kind]
```

8. **`tests/support/reread.py`**. `TRACE`, `trace_mark`, `traced_refusals` and `frames_of_kind` go, with the imports only they used: `json`, `os` and `Signal`.

9. **`tests/support/file_routes.py`**. `TRACE`, `trace_mark`, `trace_records` and `traced_refusals` go, with the imports only they used: `json`, `os` and, from `signals_gen`, `Signal`. New, with its imports:

```python
from support.server_trace import trace_records
```

10. **`tests/support/session_turns.py`**. With its imports, new:

```python
from topologies.session.session_records.session_record import turn_replies
```

At its end, new:

```python


def last_reply(events: list[dict[str, Any]]) -> str:
    replies = turn_replies(events)
    return replies[-1][1] if replies else ""
```

11. **`tests/backend/sessions/conftest.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""For a test that asks for it, every language view is worked out in a child process."""

from __future__ import annotations

import pytest
from topologies.session.language_analysis import child_process


@pytest.fixture
def compute_in_a_child(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(child_process, "LANGUAGE_IN_PROCESS_MAX_BYTES", 0)
```

Three files hold it as a fixture that each of their tests takes unasked. Each takes the shared one for the whole file, in the same place:

```
perl -0777 -pi -e 's{\@pytest\.fixture\(autouse=True\)\ndef _compute_in_a_child\(monkeypatch: pytest\.MonkeyPatch\) -> None:\n    monkeypatch\.setattr\(child_process, "LANGUAGE_IN_PROCESS_MAX_BYTES", 0\)\n}{pytestmark = pytest.mark.usefixtures("compute_in_a_child")\n}' tests/backend/sessions/test_language_in_child.py tests/backend/sessions/test_language_route.py tests/backend/sessions/test_session_language_single_flight.py
```

12. The copies. The program is run once and not kept. `FORMS` holds each form a copy has today, under its new home:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from pathlib import Path

FORMS = '''
from support.server_trace import trace_mark
def form(): return len(TRACE.read_text().splitlines()) if TRACE.exists() else 0
from support.server_trace import trace_records
def form(a): return [json.loads(b) for b in TRACE.read_text().splitlines()[a:]]
from support.file_routes import wait_for
def form(a, b, c=10.0):
    d = time.monotonic() + c
    while time.monotonic() < d:
        if a():
            return
        time.sleep(0.02)
    raise AssertionError(f"never happened: {b}")
from support.session_turns import record_events
def form(a): return list(read_record(a, resolve_blobs=True))
from support.record_frames import read_frames
def form(a): return list(read_record(a))
from support.record_frames import frames_of_kind
def form(a, b): return [c for c in a if c["kind"] == b]
from support.record_frames import frame_fields
def form(a, b, **c): return {"seq": a, "kind": b, "payload": c}
from support.session_turns import last_reply
def form(a):
    b = turn_replies(a)
    return b[-1][1] if b else ""
from support.session_turns import last_reply
def form(a):
    b = turn_replies(a)
    if not b:
        return ""
    return b[-1][1]
from support.git_commands import git
def form(a, *b): return subprocess.run(["git", "-C", str(a), *b], capture_output=True, text=True, check=True).stdout
from support.git_commands import git
def form(a, *b): return subprocess.run(["git", "-C", str(a), *b], check=True, capture_output=True, text=True).stdout
from support.git_commands import git_value
def form(a, *b): return subprocess.run(["git", "-C", str(a), *b], capture_output=True, text=True, check=True).stdout.strip()
from support.serving import post
def form(a, b, c=30):
    d, e = call("POST", a, b, timeout=c)
    return d, e
from support.serving import post
def form(a, b):
    d, e = call("POST", a, b, timeout=30)
    return d, e
from support.serving import post_accepted
def form(a, b):
    d, e = call("POST", a, b, timeout=30)
    assert d < 400, (d, e)
    return d, e
from support.serving import create_session
def form(a, b, c):
    d, e = _post_json(a + "/api/session", {"driver": "deterministic", "name": c, "workspace": str(b)})
    return e["session_id"]
from support.serving import create_session
def form(a, b, c=None):
    d, e = _post_json(a + "/api/session", {"driver": "deterministic", "name": c, "workspace": str(b)})
    return e["session_id"]
from support.tool_argument_calls import recorded_arguments
def form(a, b, c):
    d, (e, f) = parse_tool_call({"tool_calls": [{"function": {"name": a, "arguments": b}}]}, c)
    assert d == "tool" and e == a
    return list(f)
import base
@pytest.fixture
def form(a):
    with serving(a) as b:
        yield b
import base_and_store
@pytest.fixture
def form(a):
    with serving(a) as b:
        yield b, a.sessions.base
import cache
@pytest.fixture()
def form(): return DriverContextCache()
'''
FIXTURE_FOLDERS = {
    "base": "tests/backend/",
    "base_and_store": "tests/backend/",
    "cache": "tests/topologies/session/model_drivers/",
}


def shape(function):
    function = ast.parse(ast.unparse(function)).body[0]
    names = {}
    function.name, function.returns = "form", None
    for node in ast.walk(function):
        if isinstance(node, ast.arg):
            node.annotation = None
            names.setdefault(node.arg, f"n{len(names)}")
    for node in ast.walk(function):
        if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
            names.setdefault(node.id, f"n{len(names)}")
    for node in ast.walk(function):
        if isinstance(node, ast.arg):
            node.arg = names[node.arg]
        elif isinstance(node, ast.Name):
            node.id = names.get(node.id, node.id)
    return ast.dump(function)


def homes():
    body = ast.parse(FORMS).body
    for place, form in zip(body[::2], body[1::2], strict=True):
        yield shape(form), (getattr(place, "module", None), place.names[0].name)


HOMES = dict(homes())
FUNCTIONS = (ast.FunctionDef, ast.AsyncFunctionDef)


def copies(path, tree):
    for node in tree.body:
        if isinstance(node, ast.FunctionDef) and shape(node) in HOMES:
            module, name = HOMES[shape(node)]
            if module or path.startswith(FIXTURE_FOLDERS[name]):
                yield node, module, name


def renamed_uses(tree, gone, old, new, is_fixture):
    scopes = [f for f in ast.walk(tree) if isinstance(f, FUNCTIONS) and f not in gone]
    if is_fixture:
        scopes = [f for f in scopes if old in {a.arg for a in f.args.args}]
        for function in scopes:
            for argument in function.args.args:
                if argument.arg == old:
                    yield argument.lineno, argument.col_offset, old, new
    else:
        for function in scopes:
            held = {a.arg for a in ast.walk(function) if isinstance(a, ast.arg)}
            held |= {n.id for n in ast.walk(function) if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Store)}
            assert new not in held, (function.name, new)
        scopes = [tree]
    for scope in scopes:
        for node in ast.walk(scope):
            if isinstance(node, ast.Name) and node.id == old:
                yield node.lineno, node.col_offset, old, new


def rewritten(path, text):
    tree = ast.parse(text)
    found = list(copies(path, tree))
    if not found:
        return text
    gone = {node for node, _, _ in found}
    uses = {
        use
        for node, module, name in found
        if node.name != name
        for use in renamed_uses(tree, gone, node.name, name, module is None)
    }
    lines = text.splitlines(keepends=True)
    for number, start, old, new in sorted(uses, reverse=True):
        line = lines[number - 1].encode()
        lines[number - 1] = (line[:start] + new.encode() + line[start + len(old) :]).decode()
    for node in sorted(gone, key=lambda node: node.lineno, reverse=True):
        first = min([node.lineno, *(d.lineno for d in node.decorator_list)])
        lines[first - 1 : node.end_lineno] = []
    last = max(
        n.end_lineno for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) and n.lineno < min(g.lineno for g in gone)
    )
    new = {f"from {module} import {name}\n" for _, module, name in found if module}
    lines[last:last] = sorted(new)
    return "".join(lines)


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
changed = []
for path in files.stdout.splitlines():
    if path.startswith("tests/support/") or path.endswith("conftest.py"):
        continue
    old = Path(path).read_text(encoding="utf-8")
    new = rewritten(path, old)
    if new != old:
        Path(path).write_text(new, encoding="utf-8")
        changed.append(path)
print(len(changed), "files", *changed, sep="\n")
PY
```

13. Whoever took a moved name from `file_routes` or `reread` takes it from its new home, and a test's own `TRACE` is the shared one:

```
uv run --project . python - <<'PY'
import ast
import subprocess
from collections import defaultdict
from pathlib import Path

MOVED = {
    "support.file_routes": {"TRACE", "trace_mark", "trace_records", "traced_refusals"},
    "support.reread": {"TRACE", "trace_mark", "traced_refusals", "frames_of_kind"},
}
HOME = defaultdict(lambda: "support.server_trace", frames_of_kind="support.record_frames")


def rewritten(text):
    tree, lines = ast.parse(text), text.splitlines(keepends=True)
    edits = []
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module in MOVED:
            homes = defaultdict(list)
            for alias in node.names:
                moved = alias.name in MOVED[node.module]
                homes[HOME[alias.name] if moved else node.module].append(ast.unparse(alias))
            if list(homes) != [node.module]:
                mark = "  # noqa: E402" if "noqa: E402" in lines[node.end_lineno - 1] else ""
                new = [f"from {m} import {', '.join(names)}{mark}\n" for m, names in homes.items()]
                edits.append((node, new))
        elif isinstance(node, ast.Assign) and ast.unparse(node.targets[0]) == "TRACE":
            edits.append((node, []))
    own = any(new == [] for _, new in edits)
    for node, new in reversed(edits):
        lines[node.lineno - 1 : node.end_lineno] = new
    if own:
        head = [n for n in ast.parse("".join(lines)).body if isinstance(n, (ast.Import, ast.ImportFrom))]
        lines[head[-1].end_lineno : head[-1].end_lineno] = ["from support.server_trace import TRACE\n"]
    return "".join(lines)


files = subprocess.run(["git", "ls-files", "tests/*.py"], capture_output=True, text=True, check=True)
for path in map(Path, files.stdout.splitlines()):
    if path.name != "server_trace.py":
        old = path.read_text(encoding="utf-8")
        if (new := rewritten(old)) != old:
            path.write_text(new, encoding="utf-8")
PY
git add -A tests
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff check --select F401 --fix --quiet
git diff HEAD --name-only -z --diff-filter=AMR -- tests | xargs -0 uv run --project . ruff format
git add -A tests
```

### Content assertions

- **No copy is left:** the program of step 12, run again after step 13, prints `0` and changes no file. After that second run `git diff --quiet -- tests` returns 0.

- The fixture of step 11 is written once, and the three files take it. The matcher of step 12 does not look for it, so these look for its old name, for its line and for its use:

```
sh -c '! git grep -nw "_compute_in_a_child" -- tests'
test "$(git grep -lF 'setattr(child_process, "LANGUAGE_IN_PROCESS_MAX_BYTES", 0)' -- tests)" = "tests/backend/sessions/conftest.py"
test "$(git grep -lF 'pytestmark = pytest.mark.usefixtures("compute_in_a_child")' -- tests | wc -l)" -eq 3
```

- The place of the trace is written once: `test "$(git grep -lE 'SUBSTRATE_TRACE_DIR"\]\) / "server\.jsonl"' -- 'tests/*.py' | tr '\n' ' ')" = "tests/backend/sessions/test_server_session_list.py tests/support/server_trace.py "`
- The same tests are collected, by name:

```
bash -c 'uv run --project . python -m pytest tests --collect-only -q -p no:cacheprovider | sed -n "s/^tests[^:]*\.py:://p" | sort | diff "${TMPDIR:-/tmp}/tests-before-965.txt" -'
```

- `uv run --project . ruff check --isolated --select F811,F821,F401 tests` returns 0

### Command exit codes

- `uv run --project . ruff check tests` returns 0
- `uv run --project . ruff format --check tests` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check` returns 0
- `uv run --project . python scripts/checks/check_names.py` returns 0
- `uv run --project . python scripts/checks/check_private_imports.py` returns 0
- `sh -c 'git diff HEAD --name-only -z --diff-filter=AMR -- "tests/*test_*.py" | xargs -0 uv run --project . python -m pytest -k "not real_model" -q -p no:cacheprovider'` returns 0

## observation contract

None; the card changes no behavior of the app. The last command runs every test that lost a copy.

## rules

- 7: `tests/support/` is for helpers that several folders share, each module named for what it holds. A fixture stands in the `conftest.py` of the folder whose tests take it (the form, "Tests").
- 12: a copy is joined to the others because all change for the same reason.

## done criteria

A change to how the tests read the trace, read a record, run git or serve their app is made in one place.

## notes

Differences, none in what a test asserts:

- `trace_records` gives an empty list when there is no trace. Seven copies raised `FileNotFoundError` there. The one in `reread.py` did as this one does.
- `create_session` gives the id as a `str`, which it is. It waits 30 seconds for the answer, where the copy in `test_server_session_queue_cap.py` waited 60; the turns of that file keep their own limit.
- In `test_server_daemon_shutdown.py` a create that is refused stops the test at the missing id, where it stopped at the status.
- Three tests of `test_language_in_child.py` set the limit again in their bodies, one of them twice. The fixture sets it first, as the file's own did.
- `test_damage_inside_a_record.py` sets the same limit for one test, by its path in a string, and stays.
- `test_server_session_list.py` works out the place of the trace inside one test. The deck lists that file for the next writers.

Pairs stay where they are when `tests/support/` has no home for them. The deck lists them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] No observation contract is needed.
- [x] Copies that go to one home: one concept.
