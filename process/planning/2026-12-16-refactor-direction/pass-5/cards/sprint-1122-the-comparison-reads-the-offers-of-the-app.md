---
id: 1122
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1122 — the comparison reads the offers of the app

*Committed in substrate.*

## scope

`scripts/offers.py` also reads what substrate-ui offers: the routes of its server, its commands, its applications with their inputs, the tools of a session with the Structs of their arguments, and the events of the session with their fields and values. It reads the options of `server.py`, and the default of every field. With `--tool-events` the command also compares the events of the tools, which the session took from substrate before they were its own.

## prerequisites

- 1121 (the readers are in `scripts/offers.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "Pass 5", its gate
- `scripts/offers.py`, `scripts/compare_offers.py`, `tests/scripts/test_compare_offers.py`
- `src/substrate/topologies/tool_loop/events.py` at `pass1-before-build`, read with `git show`
- in `../substrate-ui`: `server.py`, `backend/handler.py`, `topologies/session/events.py`, `topologies/session/session_tools/listings.py`, `command_line/session.py`, `backend/applications/manifests/daily.manifest.toml`

## signal contract

### Emits

- none; a script outside the runtime

### Consumes

- the files under `context_files`

### Invariants

- The readers write nothing and run no code of either commit.
- Every offer the program found before, it finds still, under the same name.

## artifact contract

### Files created

- none

### Files modified

- `scripts/offers.py`
- `tests/scripts/test_compare_offers.py`
- `scripts/compare_offers.py`, its description and one more argument
- `process/WORKING_AGREEMENT.md`, one row

### Edits

1. **`scripts/offers.py`**. The imports. Old:

```python
import io
import subprocess
import tarfile
```

New:

```python
import io
import re
import subprocess
import tarfile
import tomllib
```

Old: `from typing import NamedTuple` — new: `from typing import Any, NamedTuple`.

The places. Old:

```python
CLICK_PACKAGES = ("src/substrate/cli/", "src/substrate_command_line/")
SCRIPT_FOLDERS = ("scripts/", "research/scripts/")
```

New:

```python
CLICK_PACKAGES = ("src/substrate/cli/", "src/substrate_command_line/", "command_line/")
SCRIPT_PLACES = ("scripts/", "research/scripts/", "server.py")
```

Directly below the line that begins `EXAMPLE_FOLDERS = `:

```python
TOOL_FOLDERS = ("src/substrate/tools/", "src/substrate_tools/", "topologies/session/")
SESSION_EVENTS = "topologies/session/events.py"
TOOL_LOOP_EVENTS = "src/substrate/topologies/tool_loop/events.py"
MANIFEST_FOLDERS = ("launch/manifests/", "backend/applications/manifests/")
MANIFEST_SUFFIX = ".manifest.toml"
HANDLERS = ("daemon/handler.py", "backend/handler.py")
ROUTE_FORMS = {
    "_exact": "{0}",
    "_regex": "{0}",
    "_between": "{0}*{1}",
    "_after": "{0}*",
    "_flat_after": "{0}*",
    "_cli_pty": "/api/cli/*/pty/{0}/*",
    "fullmatch": "{0}",
    "startswith": "{0}*",
}
TOOL_NAME = re.compile(r"TOOL_NAME_\w+(?:: [^=]+)? = '(\w+)'$")
METHOD = re.compile(r"_([A-Z]+)_ROUTES|do_([A-Z]+)")
```

In `Kind`, directly below `    FIELD = "field"`:

```python
    VALUE = "value"
    TOOL = "tool"
    ROUTE = "route"
    APPLICATION = "application"
    INPUT = "input"
```

Old:

```python
WITH_DEFAULT = frozenset({Kind.OPTION, Kind.PARAMETER})
```

New:

```python
WITH_DEFAULT = frozenset({Kind.OPTION, Kind.PARAMETER, Kind.INPUT})
```

In `Sources.modules`. Old:

```python
            if path.startswith(places)
        }
```

New:

```python
            if path.startswith(places) and path.endswith(".py")
        }

    def manifests(self, *places: str) -> dict[str, dict[str, Any]]:
        return {
            path: tomllib.loads(text)
            for path, text in self._texts.items()
            if path.startswith(places) and path.endswith(MANIFEST_SUFFIX)
        }
```

In `sources_at`. Old: `if path.endswith(".py")]` — new: `if path.endswith((".py", MANIFEST_SUFFIX))]`.

In `click_commands`. Old:

```python
    modules = sources.modules(*CLICK_PACKAGES)
```

New:

```python
    modules = sources.modules(*CLICK_PACKAGES)
    groups = _group_names(modules)
```

Old:

```python
                yield from _command_declarations(function.name, decorators)


def _command_declarations(
    function_name: str, decorators: Sequence[Located]
) -> Iterator[Declaration]:
```

New:

```python
                yield from _command_declarations(function.name, decorators, groups)


def _group_names(modules: Mapping[str, ast.Module]) -> dict[str, str]:
    return {
        function.name: given[0]
        for path, module in modules.items()
        for function in ast.walk(module)
        if isinstance(function, ast.FunctionDef)
        for group, _ in _calls_of("group", (Located(path, one) for one in function.decorator_list))
        if (given := _strings_given(group))
    }


def _command_declarations(
    function_name: str, decorators: Sequence[Located], groups: Mapping[str, str]
) -> Iterator[Declaration]:
```

In `_command_declarations`. Old:

```python
        name = given[0] if given else function_name.replace("_", "-")
```

New:

```python
        own_name = given[0] if given else function_name.replace("_", "-")
        group = groups.get(ast.unparse(command.func).removesuffix(".command"), "")
        name = f"{group} {own_name}".lstrip()
```

In `script_options`. Old:

```python
    for path, module in sources.modules(*SCRIPT_FOLDERS).items():
        expressions = (node for node in ast.walk(module) if isinstance(node, ast.expr))
        located = (Located(path, expression) for expression in expressions)
        for call, place in _calls_of("add_argument", located):
```

New:

```python
    for path, module in sources.modules(*SCRIPT_PLACES).items():
        for call, place in _calls_of("add_argument", _expressions(path, module)):
```

In `_class_declarations`. Old:

```python
                yield Declaration(field, f"{path}:{member.lineno}")
```

New:

```python
                written = NO_DEFAULT if member.value is None else ast.unparse(member.value)
                yield Declaration(field, f"{path}:{member.lineno}", written)
```

Directly before `def _example_of`:

```python
def session_tools(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules(*TOOL_FOLDERS).items():
        for statement in module.body:
            if named := TOOL_NAME.match(ast.unparse(statement)):
                yield Declaration(Offer(Kind.TOOL, named[1]), f"{path}:{statement.lineno}")


def tool_arguments(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules(*TOOL_FOLDERS).items():
        if any(_calls_of("Tool", _expressions(path, module))):
            yield from _session_classes(path, module)


def session_events(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules(SESSION_EVENTS).items():
        yield from _session_classes(path, module)


def tool_loop_events(library: Sources) -> Iterator[Declaration]:
    for path, module in library.modules(TOOL_LOOP_EVENTS).items():
        yield from _session_classes(path, module)


def _session_classes(path: str, module: ast.Module) -> Iterator[Declaration]:
    for statement in module.body:
        if isinstance(statement, ast.ClassDef):
            name = f"session.{statement.name}"
            yield from _class_declarations(path, name, statement, set())
            if "StrEnum" in _base_names(statement):
                yield from _members(path, name, statement)


def _members(path: str, name: str, declared: ast.ClassDef) -> Iterator[Declaration]:
    for member in declared.body:
        if isinstance(member, ast.Assign):
            offer = Offer(Kind.VALUE, f"{name}.{_assigned_name(member)}")
            yield Declaration(offer, f"{path}:{member.lineno}", ast.unparse(member.value))


def applications(sources: Sources) -> Iterator[Declaration]:
    for path, manifest in sources.manifests(*MANIFEST_FOLDERS).items():
        yield Declaration(Offer(Kind.APPLICATION, manifest["name"]), path)
        for name, given in manifest["inputs"].items():
            written = repr(given["default"]) if "default" in given else NO_DEFAULT
            yield Declaration(Offer(Kind.INPUT, f"{manifest['name']}.{name}"), path, written)


def server_routes(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules(*HANDLERS).items():
        for statement in ast.walk(module):
            if method := _method_answered(statement):
                yield from _routes_in(path, method, statement)


def _method_answered(statement: ast.AST) -> str | None:
    match statement:
        case ast.AnnAssign(target=ast.Name(id=name)) | ast.FunctionDef(name=name):
            named = METHOD.fullmatch(name)
            return named and (named[1] or named[2])
    return None


def _routes_in(path: str, method: str, statement: ast.AST) -> Iterator[Declaration]:
    for form, route in ROUTE_FORMS.items():
        for call, place in _calls_of(form, _expressions(path, statement)):
            given = (text.replace("([^/]+)", "*") for text in _strings_given(call))
            yield Declaration(Offer(Kind.ROUTE, f"{method} {route.format(*given)}"), place)


```

Directly before `def _calls_of`:

```python
def _expressions(path: str, node: ast.AST) -> Iterator[Located]:
    return (Located(path, one) for one in ast.walk(node) if isinstance(one, ast.expr))


```

In `READERS`, directly below `    example_topologies,`:

```python
    session_tools,
    tool_arguments,
    session_events,
    applications,
    server_routes,
```

2. **`scripts/compare_offers.py`**, in its description. Old:

```
offer is a public name of `substrate`, a command or one of its options, an example topology or one
of its parameters, and a Struct of an example topology, such as an event, or one of its fields. They
are read from the source text, so nothing of either commit is run. An option and a parameter have a
default, which is compared as it is written.
```

New:

```
offer of either repository is a command or one of its options, a tool of a session, and a Struct of
a tool's arguments or one of its fields. Those of substrate are also a public name, an example
topology or one of its parameters, and the Structs of an example. Those of substrate-ui are also a
route of its server, an application or one of its inputs, and the events of the session with their
fields and values. They are read from the text of the files, so nothing of either commit is run. An
option, a parameter, an input and a field have a default, which is compared as it is written.

The session of substrate-ui took the events of its tools from substrate before they were its own.
With `--tool-events` they are read from a COMMIT of substrate in FOLDER, beside what BEFORE offered.
```

In its usage. Old:

```
    uv run python scripts/compare_offers.py BEFORE AFTER CHANGES [--repository FOLDER]
```

New:

```
    uv run python scripts/compare_offers.py BEFORE AFTER CHANGES
        [--repository FOLDER] [--tool-events FOLDER COMMIT]
```

The import. Old:

```python
from offers import Declaration, Offer, offers_of, sources_at
```

New:

```python
from offers import Declaration, Offer, offers_of, sources_at, tool_loop_events
```

In `main`. Old:

```python
    given = parser.parse_args(argv)
    comparison = Comparison(
        offers_of(sources_at(given.repository, given.before)),
```

New:

```python
    parser.add_argument("--tool-events", nargs=2, default=(), metavar=("FOLDER", "COMMIT"))
    given = parser.parse_args(argv)
    before = offers_of(sources_at(given.repository, given.before))
    if given.tool_events:
        folder, commit = given.tool_events
        borrowed = {one.offer: one for one in tool_loop_events(sources_at(Path(folder), commit))}
        if not borrowed:
            parser.error(f"{commit} of {folder} holds no events of the tool loop")
        before |= borrowed
    comparison = Comparison(
        before,
```

3. **`tests/scripts/test_compare_offers.py`**. Directly before the line `DEBATE_CLASS = (`:

```python
APP = {
    "command_line/session.py": (
        '@click.group("session")\ndef session_group(): ...\n\n\n'
        '@session_group.command("ls")\n@click.option("--all", is_flag=True)\ndef listed(): ...\n'
    ),
    "daemon/handler.py": (
        '_GET_ROUTES: tuple[Route, ...] = ((_between("/api/session/", "/runs"), runs),)\n\n\n'
        "class Handler:\n    def do_DELETE(self):\n"
        '        if self.path.startswith("/api/session/"):\n            delete(self)\n'
    ),
    "launch/manifests/daily.manifest.toml": (
        'name = "daily"\n\n[inputs]\ndriver_model = {type = "string", default = "claude"}\n'
    ),
    "server.py": 'parser.add_argument("--port", type=int, default=8765)\n',
    "topologies/session/events.py": "class Park(Struct, frozen=True):\n    reason: str\n",
    "topologies/session/session_tools/listings.py": (
        'TOOL_NAME_LIST: Final[str] = "list_records"\n\n\n'
        "class ListArgs(Struct, frozen=True):\n    limit: int\n\n\n"
        "def listing():\n    return Tool(TOOL_NAME_LIST, args_type=ListArgs)\n"
    ),
}
TOOL_EVENTS = (
    'class Origin(StrEnum):\n    REPLY = "reply"\n    MCP = "mcp"\n\n\n'
    "class ToolCall(Struct, frozen=True):\n    call_id: str\n    origin: str = Origin.REPLY\n"
)
MOVED_APP = {
    "backend/handler.py": (
        '_GET_ROUTES: tuple[Route, ...] = ((_between("/api/session/", "/runs"), runs),)\n'
        '_DELETE_ROUTES: tuple[Route, ...] = ((_regex(r"/api/session/([^/]+)"), delete),)\n'
    ),
    "backend/applications/manifests/daily.manifest.toml": APP[
        "launch/manifests/daily.manifest.toml"
    ],
} | {path: text for path, text in APP.items() if not path.startswith(("daemon/", "launch/"))}
```

At the end of the file:

```python
def test_the_app_is_compared_across_the_move_of_its_folders(compare):
    told = ["12 offers before, 0 changes named by a line above"]

    assert compare(APP, MOVED_APP) == (0, told)


@pytest.mark.parametrize(
    ("path", "lost"),
    [
        ("command_line/session.py", ["command session ls", "option session ls --all"]),
        (
            "backend/handler.py",
            ["route DELETE /api/session/*", "route GET /api/session/*/runs"],
        ),
        (
            "backend/applications/manifests/daily.manifest.toml",
            ["application daily", "input daily.driver_model"],
        ),
        ("server.py", ["option server.py --port"]),
        ("topologies/session/events.py", ["field session.Park.reason", "struct session.Park"]),
        (
            "topologies/session/session_tools/listings.py",
            ["field session.ListArgs.limit", "struct session.ListArgs", "tool list_records"],
        ),
    ],
)
def test_each_kind_of_offer_of_the_app_that_is_gone_is_a_loss(compare, path, lost):
    code, lines = compare(APP, {kept: text for kept, text in MOVED_APP.items() if kept != path})

    assert code == 1
    assert sorted(_refused(lines)) == [f"LOST {offer}: no line names it" for offer in lost]


@pytest.mark.parametrize(
    ("old", "new", "told"),
    [
        ("    origin: str = Origin.REPLY\n", "", "LOST field session.ToolCall.origin"),
        ('    MCP = "mcp"\n', "", "LOST value session.Origin.MCP"),
        ('"mcp"', '"channel"', "CHANGED value session.Origin.MCP: 'mcp'"),
        ("Origin.REPLY", "Origin.MCP", "CHANGED field session.ToolCall.origin: Origin.REPLY"),
    ],
)
def test_a_tool_event_the_app_took_from_the_library_is_compared(compare, library, old, new, told):
    options = library({TOOL_LOOP_EVENTS: TOOL_EVENTS})
    path = "topologies/session/events.py"
    kept = MOVED_APP | {path: MOVED_APP[path] + TOOL_EVENTS}
    lossy = MOVED_APP | {path: MOVED_APP[path] + TOOL_EVENTS.replace(old, new)}

    code, lines = compare(APP, kept, options=options)
    changed_code, changed_lines = compare(APP, lossy, options=options)

    assert (code, _refused(lines)) == (0, [])
    assert changed_code == 1
    assert [line for line in _refused(changed_lines) if line.startswith(told)]


def test_a_library_without_tool_events_is_refused(compare, library):
    with pytest.raises(SystemExit):
        compare(APP, MOVED_APP, options=library({"notes.txt": "no events here\n"}))


def test_an_input_with_another_default_is_told(compare):
    path = "backend/applications/manifests/daily.manifest.toml"

    code, lines = compare(APP, MOVED_APP | {path: MOVED_APP[path].replace("claude", "codex")})

    (changed,) = _refused(lines)
    assert code == 1
    assert changed.startswith("CHANGED input daily.driver_model: 'claude' at ")
```

The import. Old:

```python
from compare_offers import main  # noqa: E402
```

New:

```python
from compare_offers import main  # noqa: E402
from offers import TOOL_LOOP_EVENTS  # noqa: E402
```

In the fixture `compare`. Old:

```python
    def run(before, after, changes="ruling = []\n"):
```

New:

```python
    def run(before, after, changes="ruling = []\n", options=()):
```

Old:

```python
        code = main([*commits, str(rulings), "--repository", str(folder)])
```

New:

```python
        code = main([*commits, str(rulings), "--repository", str(folder), *options])
```

Directly before `def _moved_to`:

```python
@pytest.fixture
def library(tmp_path):
    folder = tmp_path / "library"
    folder.mkdir()
    repository = Repository(folder)

    def options(files):
        return ("--tool-events", str(folder), repository.commit(files))

    return options


```

4. **`process/WORKING_AGREEMENT.md`**, in the row that begins `| What one commit offered and another does not |`. Old:

```
Reads both commits from git and compares
```

New:

```
Reads both commits from git, of this repository or with `--repository` of substrate-ui, whose routes, commands, applications, session tools and session events it reads too, with `--tool-events` for those the session took from here, and compares
```

5. The format: `uv run --locked --extra dev --python 3.12 ruff format scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py`.

### Content assertions

- The readers find what the app offered before the refactor, each kind of it:

```
uv run --locked --extra dev --python 3.12 python - <<'PY'
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, "scripts")
from offers import Offer, offers_of, sources_at, tool_loop_events

borrowed = {one.offer.name: one.default for one in tool_loop_events(sources_at(Path(), "pass1-before-build"))}
assert len(borrowed) == 26, borrowed
assert borrowed["session.ToolCall.origin"] == "ToolCallOrigin.REPLY"
assert borrowed["session.ToolCallOrigin.MCP"] == "'mcp'"

app = offers_of(sources_at(Path("../substrate-ui"), "main"))
for text in (
    "route GET /api/applications",
    "route POST /api/topology/*/run",
    "route PUT /api/session/*/file",
    "route DELETE /api/session/*",
    "command session ls",
    "command bundle ls",
    "option daemon --foreground",
    "option server.py --host",
    "option server.py --port",
    "tool run_topology",
    "tool delegate",
    "application pair_coding",
    "input daily.driver_model",
    "struct session.UserMessage",
    "struct session.RunTopologyArgs",
):
    assert Offer.from_text(text) in app, text
kinds = Counter(str(offer.kind) for offer in app)
assert (kinds["route"], kinds["command"], kinds["tool"], kinds["application"]) == (53, 13, 11, 2), kinds
PY
```

- The size stays under the app's limit: `sh -c 'for file in scripts/offers.py scripts/compare_offers.py; do test "$(wc -l < "$file")" -le 500 || exit 1; done'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 python scripts/compare_offers.py pass1-before-build HEAD scripts/offer_changes.toml` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/offers.py scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy --strict scripts/offers.py scripts/compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_compare_offers.py tests/test_structure.py` returns 0

## observation contract

The tests make a small app in two commits, before and after its folders move, and read what the program prints and its exit code.

## rules

- 12: the readers use `_calls_of`, `_strings_given` and `_class_declarations` of card 1088, and `tomllib` reads a manifest.
- 13: five more functions in the table `READERS` (Strategy); the comparison does not change. `tool_loop_events` is not in the table, because it reads another repository than the one compared.
- 14: `server_routes` finds the methods, and `_routes_in` reads the routes of one.

## done criteria

The program tells of a route, a command, an application, an input, a tool, a session's event, a field or a value that the app had at one commit and lacks at another, and of a default that differs.

## notes

`backend/handler.py` gives each route as a call, such as `_between("/api/session/", "/runs")`. A route's name here is its path with a `*` for each part a request fills in. Before card 611 `do_PUT`, `do_PATCH` and `do_DELETE` asked after their paths inside the method, with `fullmatch` and `startswith`; the readers know both forms, so the two compare alike. A route written with a matcher that `ROUTE_FORMS` does not have would be told as lost, and not passed over.

Two groups of commands have an `ls`, so a command of a group is named with its group. The commands of substrate stand in no named group, and keep their names.

The tools of a session that come from the suite, such as `bash`, are read from the packages of substrate. They raise the number of substrate's offers at `pass1-before-build` by 21, and none of them is lost.

On `main` the session imports `ToolCall`, `ToolResult`, `ToolProgress`, `FinalAnswer` and `ToolCallOrigin` from `substrate.topologies.tool_loop.events`; since card 393 its own `events.py` declares them. Without `--tool-events` a field lost on the way from one repository to the other would not be told. The five hold 4 Structs, 20 fields and 2 values. A commit of substrate without them ends the command with exit 2, so that a wrong commit does not read as nothing lost.

The default of a field is now compared in substrate too. On 2026-12-20, 16 fields of `pass1-before-build` had one, none differed at HEAD, and no card of pass 5 writes another.

The program compares the names and defaults of fields, and not their types. Card 1123 lists what else it does not read.

The routes `/` and the window's files are no row of the two tables: the server answers them from the built folder, and `tests/backend/runs/test_read_api.py` asks for them.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
