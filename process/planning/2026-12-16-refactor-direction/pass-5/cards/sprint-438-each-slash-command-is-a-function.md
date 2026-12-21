---
id: 438
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 438 — each slash command is a function

*Committed in substrate-ui.*

## scope

In `command_line/chat.py` class `SlashRouter` holds the session's id and the context that waits for the next message, and a table gives each slash command its function. It takes the place of `slash_route`, one function of 136 lines that changed a dict its caller gave it.

## prerequisites

- 421, 433 (change `command_line/chat.py`)
- 432 (rewrites the client the commands call)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `command_line/chat.py`, as card 433 leaves it
- `command_line/daemon_client.py`, as card 432 leaves it
- `tests/orchestration/command_line/test_chat_slash_commands.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- Every command, every list and every printed text stays, the help among them.
- `/exit` and a line with no slash are sent to the session as messages.
- A context goes with the next message once.

## artifact contract

### Files created

- none

### Files modified

- `command_line/chat.py`
- `tests/orchestration/command_line/test_chat_slash_commands.py`
- `scripts/complexity_baseline.json` and `scripts/baselines/names.json`, the entries of the two files
- `WORKING_AGREEMENT.md`, one row

### Edits

1. **`command_line/chat.py`**. The imports. Old:

```python
import os
from enum import StrEnum
```

New:

```python
import os
from collections.abc import Callable
from enum import StrEnum
```

The whole function `slash_route`, from `def slash_route(` to its last `return True`, gives way to this:

```python
def _print_help(_arguments: list[str]) -> None:
    console.print(_SLASH_HELP)


def _inspect_record(arguments: list[str]) -> None:
    if not arguments:
        console.print("[repl] /inspect <record-path>")
        return
    try:
        for line in narrate(read_record(Path(arguments[0]))):
            console.print(str(line))
    except Exception as exc:  # noqa: BLE001 — surface as a repl message
        console.print(f"[repl] /inspect failed: {type(exc).__name__}: {exc}")


def _replay_record(arguments: list[str]) -> None:
    if not arguments:
        console.print("[repl] /replay <record-path>")
        return
    try:
        assert_replayable(Path(arguments[0]), "3a")
        console.print(f"[repl] {arguments[0]}: byte-identical replay at Level-3(a)")
    except Exception as exc:  # noqa: BLE001 — any fault of the record or the replay is a repl message
        console.print(f"[repl] /replay failed: {type(exc).__name__}: {exc}")


def _refuse_run(_arguments: list[str]) -> None:
    console.print(
        "[repl] /run — POST /api/topology/<name>/run is a piece-E endpoint; not yet shipped."
    )


def _list_sessions() -> None:
    try:
        buckets = daemon_client.list_sessions()
    except DaemonError as exc:
        console.print(f"[repl] /list failed: HTTP {exc.status}")
        return
    for bucket, entries in buckets.items():
        for entry in entries:
            name = entry.get("name") or entry["session_id"]
            console.print(f"[{bucket}] {name} ({entry['driver']})")


def _list_topologies() -> None:
    for name in sorted(load_manifests()):
        console.print(name)


def _list_records() -> None:
    console.print("[repl] /list records — reads the record dir; not implemented yet")


def _list_applications() -> None:
    console.print(
        "[repl] /list applications — GET /api/applications is a piece-E endpoint; not yet shipped"
    )


_LISTINGS: dict[str, Callable[[], None]] = {
    ListTarget.SESSIONS: _list_sessions,
    ListTarget.TOPOLOGIES: _list_topologies,
    ListTarget.RECORDS: _list_records,
    ListTarget.APPLICATIONS: _list_applications,
}


def _list_resources(arguments: list[str]) -> None:
    target = arguments[0] if arguments else ListTarget.SESSIONS.value
    if target not in _LISTINGS:
        console.print(
            f"[repl] /list {target}: unknown target; "
            f"valid targets: {[valid.value for valid in ListTarget]}"
        )
        return
    _LISTINGS[target]()


def _parse_range(text: str) -> tuple[int, int]:
    first, dash, last = text.partition("-")
    if not dash:
        raise ValueError("range must be <lo>-<hi>")
    return int(first), int(last)


def _kinds_after_flag(arguments: list[str]) -> list[str]:
    if "--kind" not in arguments:
        return []
    position = arguments.index("--kind")
    return arguments[position + 1 : position + 2]


class SlashRouter:
    def __init__(self, session_id: str) -> None:
        self._session_id = session_id
        self._context: dict[str, Any] | None = None
        self._commands: dict[str, Callable[[list[str]], None]] = {
            SlashCommand.HELP: _print_help,
            SlashCommand.MODEL: self._set_model,
            SlashCommand.TOOLS: self._set_tools,
            SlashCommand.CONTEXT: self._set_context,
            SlashCommand.INSPECT: _inspect_record,
            SlashCommand.LIST: _list_resources,
            SlashCommand.REPLAY: _replay_record,
            SlashCommand.RUN: _refuse_run,
        }

    def route(self, line: str) -> bool:
        words = line.split()
        if not words or not words[0].startswith("/") or words[0] == SlashCommand.EXIT:
            return False
        command, *arguments = words
        if command in self._commands:
            self._commands[command](arguments)
        else:
            console.print(f"[repl] unknown slash: {command}. Try /help.")
        return True

    def take_context(self) -> dict[str, Any] | None:
        context, self._context = self._context, None
        return context

    def _set_model(self, arguments: list[str]) -> None:
        if len(arguments) != 1:
            console.print("[repl] /model requires exactly one driver name")
            return
        try:
            daemon_client.patch_session(self._session_id, driver=arguments[0])
            console.print(f"[repl] driver → {arguments[0]} (next turn)")
        except DaemonError as exc:
            console.print(f"[repl] /model failed: HTTP {exc.status}: {exc.body}")

    def _set_tools(self, arguments: list[str]) -> None:
        if len(arguments) != 1:
            console.print(
                "[repl] /tools requires a comma-separated list, e.g. `/tools read_file,grep`"
            )
            return
        tools = [name.strip() for name in arguments[0].split(",") if name.strip()]
        try:
            daemon_client.patch_session(self._session_id, tools=tools)
            console.print(f"[repl] tools → {tools} (next turn)")
        except DaemonError as exc:
            console.print(f"[repl] /tools failed: HTTP {exc.status}: {exc.body}")

    def _set_context(self, arguments: list[str]) -> None:
        if not arguments:
            console.print("[repl] /context <lo-hi> [--kind K]")
            return
        try:
            first, last = _parse_range(arguments[0])
        except ValueError as exc:
            console.print(f"[repl] /context range parse failed: {exc}")
            return
        kinds = _kinds_after_flag(arguments)
        self._context = {"parent_seq_range": [first, last], "kinds": kinds}
        console.print(
            f"[repl] context pending: seq {first}..{last}" + (f" kinds={kinds}" if kinds else "")
        )
```

In `_repl`. Old:

```python
    pending_context: dict[str, Any] = {}
    session_ended = False
```

New:

```python
    router = SlashRouter(sid)
    session_ended = False
```

Old:

```python
            if slash_route(line, session, pending_context):
                continue
            turn_context = pending_context.copy() if pending_context else None
            pending_context.clear()
            turn_in_flight.set()
            try:
                result = daemon_client.turn(sid, line, context=turn_context)
```

New:

```python
            if router.route(line):
                continue
            turn_in_flight.set()
            try:
                result = daemon_client.turn(sid, line, context=router.take_context())
```

2. **`tests/orchestration/command_line/test_chat_slash_commands.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The chat loop's slash router. The state-changing slashes (`/model`, `/tools`, `/list`) run
against a daemon served in this process, so each test checks both the request the command line sent
and the state the daemon holds afterward. The slashes that never reach the daemon are checked
alone."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
import server

from command_line import daemon_client
from command_line.chat import ListTarget, SlashCommand, SlashRouter
from command_line.console import console
from served_daemon import served_daemon
from topologies.session.session_vocabulary.kinds import END_ON_EXIT_SENTINEL


@pytest.fixture(scope="module")
def daemon(tmp_path_factory: pytest.TempPathFactory) -> Iterator[server.App]:
    with served_daemon(tmp_path_factory.mktemp("daemon-base")) as (app, _base):
        yield app


@pytest.fixture
def session_id(daemon: server.App) -> str:
    return str(daemon_client.create_session(driver="deterministic")["session_id"])


@pytest.fixture
def router() -> SlashRouter:
    return SlashRouter("s_not_asked")


@pytest.fixture(autouse=True)
def printed(monkeypatch: pytest.MonkeyPatch) -> list[str]:
    lines: list[str] = []
    monkeypatch.setattr(console, "print", lambda line: lines.append(str(line)))
    return lines


def test_help_names_every_command(router: SlashRouter, printed: list[str]) -> None:
    assert router.route("/help") is True

    assert [command for command in SlashCommand if command.value not in printed[0]] == []


@pytest.mark.parametrize("line", ["/exit", "hello there", ""])
def test_a_message_is_left_to_the_session(router: SlashRouter, line: str) -> None:
    assert router.route(line) is False


def test_the_word_that_ends_a_chat_is_the_one_that_ends_a_session() -> None:
    assert SlashCommand.EXIT.value == END_ON_EXIT_SENTINEL


def test_a_context_goes_with_the_next_message_once(router: SlashRouter) -> None:
    assert router.route("/context 3-9 --kind ToolResult") is True

    assert router.take_context() == {"parent_seq_range": [3, 9], "kinds": ["ToolResult"]}
    assert router.take_context() is None


@pytest.mark.parametrize(
    ("line", "said"),
    [
        ("/context", "[repl] /context <lo-hi> [--kind K]"),
        ("/context 39", "[repl] /context range parse failed: range must be <lo>-<hi>"),
        ("/inspect", "[repl] /inspect <record-path>"),
        ("/model", "[repl] /model requires exactly one driver name"),
        ("/nonsense", "[repl] unknown slash: /nonsense. Try /help."),
        ("/replay", "[repl] /replay <record-path>"),
    ],
)
def test_a_command_given_wrongly_says_how_it_is_given(
    router: SlashRouter, printed: list[str], line: str, said: str
) -> None:
    assert router.route(line) is True

    assert printed == [said]
    assert router.take_context() is None


@pytest.mark.parametrize("line", ["/run coding_flow", "/list applications"])
def test_a_command_that_is_not_shipped_says_so_and_leaves_no_context(
    router: SlashRouter, printed: list[str], line: str
) -> None:
    assert router.route(line) is True

    assert line.split()[0] in printed[0] and "not yet shipped" in printed[0]
    assert router.take_context() is None


def test_an_unknown_list_is_named_beside_the_valid_ones(
    router: SlashRouter, printed: list[str]
) -> None:
    assert router.route("/list bogus") is True

    assert "bogus" in printed[0]
    assert [target for target in ListTarget if target.value not in printed[0]] == []


def test_a_record_that_cannot_be_read_is_reported(router: SlashRouter, printed: list[str]) -> None:
    router.route("/inspect /nonexistent/record")
    assert printed == []
    router.route("/replay /nonexistent/record")
    assert printed[0].startswith("[repl] /replay failed: ")


def test_model_changes_the_sessions_driver(daemon: server.App, session_id: str) -> None:
    assert SlashRouter(session_id).route("/model claude") is True

    assert daemon.sessions.catalog.get(session_id).driver == "claude"


def test_tools_changes_the_sessions_tools(daemon: server.App, session_id: str) -> None:
    assert SlashRouter(session_id).route("/tools read_file,grep") is True

    assert daemon.sessions.catalog.get(session_id).tools == ("read_file", "grep")


def test_list_shows_the_sessions_of_the_daemon(session_id: str, printed: list[str]) -> None:
    assert SlashRouter(session_id).route("/list sessions") is True

    assert any(session_id in line for line in printed)
```

3. The baselines. `slash_route` leaves the first. In the second, `chat.py` goes from 5 to 3, and the test's entry goes:

```
uv run --project . python scripts/check_complexity.py --prune
perl -ni -e 's{("substrate-ui/command_line/chat\.py": )5}{${1}3}; print unless m{"substrate-ui/tests/orchestration/command_line/test_chat_slash_commands\.py"}' scripts/baselines/names.json
```

4. **`WORKING_AGREEMENT.md`**, the row of the `chat` verb. Old:

```
(`chat`, `slash_route`, `SlashCommand`, `ListTarget`)
```

New:

```
(`chat`, `SlashRouter`, `SlashCommand`, `ListTarget`)
```

### Content assertions

- `sh -c '! git grep -nP "\bslash_route\b" -- "*.py" WORKING_AGREEMENT.md scripts/complexity_baseline.json ":(exclude)_deprecated" ":(exclude)runs" ":(exclude)process"'`
- `grep -q '"substrate-ui/command_line/chat.py": 3,' scripts/baselines/names.json`
- `python3 -c 'import json; json.load(open("scripts/baselines/names.json"))'`

### Command exit codes

- `uv run --project . ruff check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff format --check command_line tests/orchestration/command_line` returns 0
- `uv run --project . ruff check --isolated --line-length 100 --target-version py312 --select D100,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,PT011 tests/orchestration/command_line/test_chat_slash_commands.py` returns 0
- `uv run --project . python ../substrate/scripts/strip_comments.py --check command_line/chat.py tests/orchestration/command_line/test_chat_slash_commands.py` returns 0
- `uv run --project . mypy server.py daemon topologies launch command_line` returns 0
- `uv run --project . lint-imports` returns 0
- `uv run --project . python scripts/check_names.py` returns 0
- `uv run --project . python scripts/check_complexity.py` returns 0
- `uv run --project . python scripts/check_dead_code.py` returns 0
- `uv run --project . python scripts/check_file_size.py` returns 0
- `uv run --project . python -m pytest tests/orchestration/command_line tests/orchestration/test_modules_import_alone.py -q -p no:cacheprovider` returns 0

## observation contract

The tests of `/model`, `/tools` and `/list` send each to a served daemon and read the state it then holds. The rest read what is printed.

## rules

- 13: a command chosen by its word is Strategy, a table of functions.
- 14: each function does one command. `_set_context` reads its range in a function that takes text and gives two numbers.
- 15: the context that waits and the session it waits for are one object's state; no caller hands in a dict to be changed.
- 19: `/inspect` and `/replay` read a file a person names, and the loop goes on whatever is wrong with it. That is the edge of the program, and each line says so.
- 21: a test asks the router, as the loop does. It replaces the terminal and nothing else.

## done criteria

No function of `chat.py` holds more than one slash command.

## notes

`test_model_slash_updates_manifest_driver_on_the_daemon` set the driver the session already had, and would have passed with no request. The test here sets another.

Every assertion of the old tests has its place in the new ones. Three are added: a range with no dash, a command without its argument, and a replay of a record that is not there. `/inspect` of a missing path prints nothing: `read_record` yields no envelopes from a directory that is not there.

`_repl` keeps its place in the complexity baseline until card 439.

`git grep` without `-P` treats `slash_route` as a substring of `slash_router`, which remains in WORKING_AGREEMENT.md and `tests/test_daemon_control_determinism.py`. C11a: `git grep -nP`.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] The module and its test, one concept.
