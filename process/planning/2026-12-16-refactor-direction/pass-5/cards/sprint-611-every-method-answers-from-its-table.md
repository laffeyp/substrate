---
id: 611
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 611 — every method answers from its table

*Committed in substrate-ui.*

## scope

In `backend/handler.py` `PATCH`, `PUT` and `DELETE` have tables of routes, as `GET` and `POST` have, and the five methods find their route with one function. The parameters `h` and `sid` are `exchange` and `session_id`.

## prerequisites

- 602 (the import of `spec_to_wire`), 609

## context_files

- `../standards/python-form.md`, rules 12, 13, 14 and 17
- `../sdd-kit-3/AGENTS.md`
- `backend/handler.py`, `backend/exchange.py`
- `backend/trace.py`, `call_site`
- `tests/test_handler_dispatch.py`, `tests/test_server_signals.py`

## signal contract

### Emits

- none — behavior-preserving. `API_REFUSED.cause` names the functions it names today: `do_GET`, `do_POST`, `do_PUT`, `do_PATCH`, `do_DELETE`, `_topology_status_query`, `_session_events_query` and `_record_events_by_path_query`.

### Consumes

- the files under `context_files`

### Invariants

- Every path reaches the route it reaches today, in the order of the tables, with the same arguments.
- A path that has no route answers 404 in the words of its method. A `GET` that has none is a file of the page.
- A fault in a route answers 500 and is traced. A fault in a `GET` is printed too.
- A foreign request is refused before its path is read.

## artifact contract

### Files created

- none

### Files modified

- `backend/handler.py`
- `tests/test_handler_dispatch.py`
- `scripts/baselines/names.json`, one entry

### Edits

1. **`backend/handler.py`**, everything below the imports. The imports stay as card 602 leaves them. New, from `Match` to the end of the file:

```python
Match = Callable[[str], tuple[str, ...] | None]
Route = tuple[Match, Callable[..., None]]


def _exact(route: str) -> Match:
    return lambda path: () if path == route else None


def _regex(pattern: str) -> Match:
    compiled = re.compile(pattern)
    return lambda path: found.groups() if (found := compiled.fullmatch(path)) else None


def _between(prefix: str, suffix: str) -> Match:
    def match(path: str) -> tuple[str, ...] | None:
        if path.startswith(prefix) and path.endswith(suffix):
            return (path[len(prefix) : -len(suffix)],)
        return None

    return match


def _after(prefix: str) -> Match:
    return lambda path: (path[len(prefix) :],) if path.startswith(prefix) else None


def _flat_after(prefix: str) -> Match:
    def match(path: str) -> tuple[str, ...] | None:
        if path.startswith(prefix) and "/" not in path[len(prefix) :]:
            return (path[len(prefix) :],)
        return None

    return match


def _cli_pty(kind: str) -> Match:
    marker = f"/pty/{kind}/"

    def match(path: str) -> tuple[str, ...] | None:
        if path.startswith("/api/cli/") and marker in path:
            head, _, login_id = path.rpartition(marker)
            return head[len("/api/cli/") :], login_id
        return None

    return match


def _query(exchange: Exchange) -> dict[str, list[str]]:
    return parse_qs(urlparse(exchange.path).query)


def _since_seq(query: dict[str, list[str]]) -> int:
    raw = query.get("since_seq", ["-1"])[0]
    try:
        return int(raw)
    except ValueError as error:
        raise ValueError(f"since_seq must be an integer, got {raw!r}") from error


def _applications_list(exchange: Exchange) -> None:
    exchange.json([spec_to_wire(spec) for spec in exchange.app.applications.specs().values()])


def _topology_status_query(exchange: Exchange, name: str) -> None:
    run_id = _query(exchange).get("run_id", [""])[0]
    if not run_id:
        exchange.error(400, "missing required query param `run_id`")
        return
    topology_status(exchange, name, run_id)


def _session_events_query(exchange: Exchange, session_id: str) -> None:
    try:
        since_seq = _since_seq(_query(exchange))
    except ValueError as error:
        exchange.error(400, str(error))
        return
    session_events(exchange, session_id, since_seq)


def _record_events_by_path_query(exchange: Exchange) -> None:
    query = _query(exchange)
    record_path = query.get("path", [""])[0]
    if not record_path:
        exchange.error(400, "path query param required")
        return
    try:
        since_seq = _since_seq(query)
    except ValueError as error:
        exchange.error(400, str(error))
        return
    record_events_by_path(exchange, record_path, since_seq)


_POST_ROUTES: tuple[Route, ...] = (
    (_exact("/api/session"), lambda exchange: session_create(exchange)),
    (
        _regex(r"/api/session/([^/]+)/runs/([^/]+)/stop"),
        lambda exchange, session_id, run_id: session_run_stop(exchange, session_id, run_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/tasks/([^/]+)/stop"),
        lambda exchange, session_id, task_id: session_task_stop(exchange, session_id, task_id),
    ),
    (
        _between("/api/session/", "/turn"),
        lambda exchange, session_id: session_turn(exchange, session_id),
    ),
    (
        _between("/api/session/", "/end"),
        lambda exchange, session_id: session_end(exchange, session_id),
    ),
    (
        _between("/api/session/", "/interrupt"),
        lambda exchange, session_id: session_interrupt(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/file/written"),
        lambda exchange, session_id: session_file_written(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/search"),
        lambda exchange, session_id: session_search_posted(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/search/replace"),
        lambda exchange, session_id: session_search_replace(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/mcp"),
        lambda exchange, session_id: session_mcp(exchange, session_id),
    ),
    (_between("/api/topology/", "/run"), lambda exchange, name: topology_run(exchange, name)),
    (_exact("/api/agent"), lambda exchange: agent_turn(exchange, _query(exchange))),
    (_exact("/api/runs/clear"), lambda exchange: runs_clear(exchange)),
    (_exact("/api/workspaces"), lambda exchange: workspace_add(exchange)),
    (
        _between("/api/cli/", "/pty/start"),
        lambda exchange, cli: cli_pty_start_endpoint(exchange, cli),
    ),
    (
        _cli_pty("stdin"),
        lambda exchange, cli, login_id: cli_pty_stdin_endpoint(exchange, cli, login_id),
    ),
    (
        _cli_pty("close"),
        lambda exchange, cli, login_id: cli_pty_close_endpoint(exchange, cli, login_id),
    ),
    (_between("/api/cli/", "/logout"), lambda exchange, cli: cli_logout_endpoint(exchange, cli)),
)

_GET_ROUTES: tuple[Route, ...] = (
    (_exact("/api/session"), lambda exchange: session_list(exchange)),
    (_exact("/api/applications"), _applications_list),
    (_between("/api/topology/", "/status"), _topology_status_query),
    (
        _after("/api/session/by-name/"),
        lambda exchange, name: session_by_name(exchange, unquote(name)),
    ),
    (
        _flat_after("/api/session/"),
        lambda exchange, session_id: session_get(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/language"),
        lambda exchange, session_id: session_language(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/children"),
        lambda exchange, session_id: session_children(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/runs"),
        lambda exchange, session_id: session_runs(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/files/watch"),
        lambda exchange, session_id: session_files_watch(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/diff"),
        lambda exchange, session_id: session_diff(exchange, session_id, _query(exchange)),
    ),
    (
        _regex(r"/api/session/([^/]+)/files/list"),
        lambda exchange, session_id: session_files_list(exchange, session_id),
    ),
    (
        _regex(r"/api/session/([^/]+)/files/find"),
        lambda exchange, session_id: session_find_names(exchange, session_id, _query(exchange)),
    ),
    (
        _regex(r"/api/session/([^/]+)/search"),
        lambda exchange, session_id: session_search(exchange, session_id, _query(exchange)),
    ),
    (
        _regex(r"/api/session/([^/]+)/bytes"),
        lambda exchange, session_id: session_bytes(exchange, session_id, _query(exchange)),
    ),
    (
        _regex(r"/api/session/([^/]+)/lines"),
        lambda exchange, session_id: session_lines(exchange, session_id, _query(exchange)),
    ),
    (
        _regex(r"/api/session/([^/]+)/(files|file)"),
        lambda exchange, session_id, kind: session_files(
            exchange, session_id, kind, _query(exchange)
        ),
    ),
    (
        _regex(r"/api/session/([^/]+)/tasks"),
        lambda exchange, session_id: session_tasks(exchange, session_id),
    ),
    (_between("/api/session/", "/events"), _session_events_query),
    (_exact("/api/records"), lambda exchange: records_list(exchange)),
    (_exact("/api/records/by-path/events"), _record_events_by_path_query),
    (_exact("/api/bundles"), lambda exchange: bundles_list(exchange)),
    (_exact("/api/models"), lambda exchange: models_endpoint(exchange)),
    (_between("/api/cli/", "/status"), lambda exchange, cli: cli_status_endpoint(exchange, cli)),
    (
        _cli_pty("stream"),
        lambda exchange, cli, login_id: cli_pty_stream_endpoint(exchange, cli, login_id),
    ),
    (_exact("/api/workspaces"), lambda exchange: workspaces_list(exchange)),
    (_exact("/api/sessions/by-workspace"), lambda exchange: sessions_by_workspace(exchange)),
    (_exact("/api/worktree_diff"), lambda exchange: worktree_diff_get(exchange)),
    (_exact("/api/assays"), lambda exchange: assays_list(exchange)),
    (_after("/api/assay/"), lambda exchange, name: assay_get(exchange, unquote(name))),
    (_exact("/api/diff"), lambda exchange: records_diff(exchange, _query(exchange))),
    (_exact("/api/resolve_child"), lambda exchange: child_name_get(exchange)),
    (_after("/api/records/"), lambda exchange, rest: record_get(exchange, rest)),
)

_PUT_ROUTES: tuple[Route, ...] = (
    (
        _regex(r"/api/session/([^/]+)/file"),
        lambda exchange, session_id: session_file_write(exchange, session_id, _query(exchange)),
    ),
)

_PATCH_ROUTES: tuple[Route, ...] = (
    (
        _regex(r"/api/session/([^/]+)"),
        lambda exchange, session_id: session_patch_and_report(exchange, session_id),
    ),
)

_DELETE_ROUTES: tuple[Route, ...] = (
    (
        _regex(r"/api/session/([^/]+)"),
        lambda exchange, session_id: session_delete(exchange, session_id),
    ),
)


def _answer_for(routes: tuple[Route, ...], path: str) -> Callable[[Exchange], None] | None:
    for match, answer in routes:
        arguments = match(path)
        if arguments is not None:
            return lambda exchange: answer(exchange, *arguments)
    return None


class Handler(Exchange):
    @property
    def _route(self) -> str:
        return unquote(urlparse(self.path).path)

    def do_POST(self) -> None:  # noqa: N802 — http.server dispatches to do_<METHOD>
        if self._refuse_foreign_host():
            return
        try:
            answer = _answer_for(_POST_ROUTES, self._route)
            if answer is None:
                self.error(404, f"no control endpoint {self._route!r}")
            else:
                answer(self)
        except Exception as error:  # noqa: BLE001 — a fault in any endpoint becomes a JSON 500
            self.fault(error)

    def do_PATCH(self) -> None:  # noqa: N802 — http.server dispatches to do_<METHOD>
        if self._refuse_foreign_host():
            return
        try:
            answer = _answer_for(_PATCH_ROUTES, self._route)
            if answer is None:
                self.error(404, f"no patch endpoint {self._route!r}")
            else:
                answer(self)
        except Exception as error:  # noqa: BLE001 — a fault in any endpoint becomes a JSON 500
            self.fault(error)

    def do_PUT(self) -> None:  # noqa: N802 — http.server dispatches to do_<METHOD>
        if self._refuse_foreign_host():
            return
        try:
            answer = _answer_for(_PUT_ROUTES, self._route)
            if answer is None:
                self.error(404, f"no put endpoint {self._route!r}")
            else:
                answer(self)
        except Exception as error:  # noqa: BLE001 — a fault in any endpoint becomes a JSON 500
            self.fault(error)

    def do_DELETE(self) -> None:  # noqa: N802 — http.server dispatches to do_<METHOD>
        if self._refuse_foreign_host():
            return
        try:
            answer = _answer_for(_DELETE_ROUTES, self._route)
            if answer is None:
                self.error(404, f"no delete endpoint {self._route!r}")
            else:
                answer(self)
        except Exception as error:  # noqa: BLE001 — a fault in any endpoint becomes a JSON 500
            self.fault(error)

    def do_GET(self) -> None:  # noqa: N802 — http.server dispatches to do_<METHOD>
        if self._refuse_foreign_host():
            return
        try:
            answer = _answer_for(_GET_ROUTES, self._route)
            if answer is None:
                self._static(self._route)
            else:
                answer(self)
        except Exception as error:  # noqa: BLE001 — a fault in any endpoint becomes a JSON 500
            traceback.print_exc()
            self.fault(error)
```

2. **`tests/test_handler_dispatch.py`**. Its docstring. Old:

```python
"""Which route function each path reaches through Handler.do_GET and Handler.do_POST (sprint 31).
```

New:

```python
"""Which route function each path reaches through the handler, by each method of HTTP it answers.
```

In `ROUTE_NAMES`. Old:

```python
    "session_create",
    "session_diff",
```

New:

```python
    "session_create",
    "session_delete",
    "session_diff",
```

Old:

```python
    "session_events",
    "session_file_written",
```

New:

```python
    "session_events",
    "session_file_write",
    "session_file_written",
```

Old:

```python
    "session_mcp",
    "session_run_stop",
```

New:

```python
    "session_mcp",
    "session_patch_and_report",
    "session_run_stop",
```

Below `POST_CASES`. Old:

```python
    ("/api/nope", ("error", (404, "no control endpoint '/api/nope'"))),
]
```

New:

```python
    ("/api/nope", ("error", (404, "no control endpoint '/api/nope'"))),
]

OTHER_CASES: list[tuple[str, str, tuple[str, tuple[Any, ...]]]] = [
    ("PUT", "/api/session/s1/file?path=f", ("session_file_write", ("s1", _qs(path="f")))),
    ("PUT", "/api/session/s1", ("error", (404, "no put endpoint '/api/session/s1'"))),
    ("PATCH", "/api/session/s1", ("session_patch_and_report", ("s1",))),
    ("PATCH", "/api/session/", ("error", (404, "no patch endpoint '/api/session/'"))),
    ("PATCH", "/api/session/a/b", ("error", (404, "no patch endpoint '/api/session/a/b'"))),
    ("PATCH", "/api/nope", ("error", (404, "no patch endpoint '/api/nope'"))),
    ("DELETE", "/api/session/s1", ("session_delete", ("s1",))),
    ("DELETE", "/api/session/", ("error", (404, "no delete endpoint '/api/session/'"))),
    ("DELETE", "/api/session/a%2Fb", ("error", (404, "no delete endpoint '/api/session/a/b'"))),
]
```

At the end of the file:

```python


@pytest.mark.parametrize(("command", "target", "expected"), OTHER_CASES)
def test_put_patch_and_delete_reach_their_routes(
    monkeypatch: pytest.MonkeyPatch,
    command: str,
    target: str,
    expected: tuple[str, tuple[Any, ...]],
) -> None:
    assert _dispatch(monkeypatch, command, target) == [expected]
```

The edits of step 2 are made and run before those of step 1, on the code of today:

```
uv run --project . python -m pytest tests/test_handler_dispatch.py -q -p no:cacheprovider
```

3. **`scripts/baselines/names.json`**. The line goes:

```json
  "substrate-ui/backend/handler.py": 80,
```

4. `uv run --project . ruff format backend/handler.py tests/test_handler_dispatch.py`

### Content assertions

- `sh -c '! git grep -nP "\b(h|sid|q|m)\b(?=[:,).])" -- backend/handler.py'`
- `sh -c 'test "$(grep -cE "= _answer_for\(_[A-Z]+_ROUTES, self\._route\)" backend/handler.py)" -eq 5'`

### Command exit codes

- `uv run --project . ruff check backend/handler.py tests/test_handler_dispatch.py` returns 0
- `uv run --project . ruff format --check backend/handler.py tests/test_handler_dispatch.py` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select N999,D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,ANN401,N801,N802,N806,E722,BLE001,S110,B904 backend/handler.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check backend/handler.py` returns 0
- `uv run --project . mypy server.py backend topologies command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python -m pytest tests/test_handler_dispatch.py tests/test_server_signals.py tests/test_server_faults.py tests/test_server.py tests/test_file_routes_guards.py tests/test_file_routes_write.py tests/test_server_session_patch.py tests/test_server_session_delete.py tests/test_server_session_tags.py tests/test_server_security_boundary_110.py tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

`test_handler_dispatch.py` sends every path through its method and reads which route it reached. `test_server_signals.py` reads the `cause` of a refusal from the trace of a served backend.

## rules

- 12: one function finds a route, where five loops and branches did.
- 13: which route a path has is a table, for every method.
- 14: `_answer_for` answers a question and sends nothing. Each method refuses, looks its route up, and then answers or tells what it has none for.
- 17: a parameter says what it is.

## done criteria

A new route is a row of a table, whatever its method.

## notes

The five methods keep their own `try` and their own 404. `call_site` gives the trace the name of the function that answers, and the tests read `do_POST` there.

The tables hold functions that call a route by its name, not the route itself, because the tests put recorders in the place of the routes after the tables are made.

`_regex(r"/api/session/([^/]+)")` takes what the branches took: an id that is not empty and holds no slash.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
