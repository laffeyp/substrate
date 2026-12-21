# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that what one commit offered and another lost or changed is told, and named or refused."""

import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).parents[2] / "scripts"))

from compare_offers import main  # noqa: E402
from offers import TOOL_LOOP_EVENTS  # noqa: E402

FACE = "src/substrate/__init__.py"
COMMANDS = "src/substrate/cli/run.py"
SCRIPT = "scripts/arena.py"
OLD_DEBATE = "src/substrate/examples/debate.py"
NEW_DEBATE = "example_topologies/debate/topology.py"

BEFORE = {
    FACE: '__all__ = ["Bus", "Registration"]\n',
    COMMANDS: (
        'tail = click.option("--tail", is_flag=True)\n\n\n'
        '@main.command()\n@click.argument("root")\n@tail\n@click.option("--strict", "is_strict")\n'
        "def run_topology(root, tail, is_strict): ...\n"
    ),
    SCRIPT: 'parser.add_argument("--image", default="arena")\n',
    OLD_DEBATE: (
        "class Turn(Struct, frozen=True):\n    speaker: int\n    text: str\n\n\n"
        "def debate_topology(*, max_rounds=3, topic='tides') -> Topology: ...\n"
    ),
}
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
DEBATE_CLASS = (
    "class Turn(Struct, frozen=True):\n    speaker: int\n    text: str\n\n\n"
    "class Conversation(Topology): ...\n\n\n"
    "class Debate(Conversation):\n    def __init__(self, *, rounds=4, topic='tides'): ...\n"
)
RENAMED = """
[[ruling]]
line = "Each topology is a named class"
[ruling.moved]
"debate.debate_topology" = "debate.Debate"
[ruling.now]
"parameter debate.Debate.max_rounds" = ["parameter debate.Debate.rounds"]
"""


class Repository:
    def __init__(self, folder):
        self._folder = folder
        self._run("init", "-q")

    def _run(self, *arguments):
        identity = ("-c", "user.name=tester", "-c", "user.email=tester@example.com")
        command = ["git", "-C", str(self._folder), *identity, *arguments]
        return subprocess.run(command, check=True, capture_output=True, text=True).stdout.strip()

    def commit(self, files):
        self._run("rm", "-rq", "--ignore-unmatch", ".")
        for name, text in files.items():
            path = self._folder / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(text)
        self._run("add", "-A")
        self._run("commit", "-q", "--allow-empty", "--no-verify", "-m", "a state")
        return self._run("rev-parse", "HEAD")


@pytest.fixture
def compare(tmp_path, capsys):
    folder = tmp_path / "repository"
    folder.mkdir()
    repository = Repository(folder)

    def run(before, after, changes="ruling = []\n", options=()):
        rulings = tmp_path / "changes.toml"
        rulings.write_text(changes)
        commits = [repository.commit(before), repository.commit(after)]
        code = main([*commits, str(rulings), "--repository", str(folder), *options])
        return code, capsys.readouterr().out.splitlines()

    return run


@pytest.fixture
def library(tmp_path):
    folder = tmp_path / "library"
    folder.mkdir()
    repository = Repository(folder)

    def options(files):
        return ("--tool-events", str(folder), repository.commit(files))

    return options


def _moved_to(text):
    kept = {path: source for path, source in BEFORE.items() if path != OLD_DEBATE}
    return kept | {NEW_DEBATE: text}


def _refused(lines):
    return [line for line in lines if line.startswith(("LOST ", "CHANGED "))]


def test_the_same_offers_are_all_kept(compare):
    told = ["13 offers before, 0 changes named by a line above"]

    assert compare(BEFORE, BEFORE) == (0, told)


@pytest.mark.parametrize(
    ("path", "text", "lost"),
    [
        (FACE, '__all__ = ["Bus"]\n', ["name Registration"]),
        (
            COMMANDS,
            BEFORE[COMMANDS].replace("@tail\n", "").replace('"--strict", ', ""),
            ["option run-topology --strict", "option run-topology --tail"],
        ),
        (SCRIPT, "", ["option scripts/arena.py --image"]),
        (
            OLD_DEBATE,
            BEFORE[OLD_DEBATE].replace("    text: str\n", "").replace(", topic='tides'", ""),
            ["parameter debate.debate_topology.topic", "field debate.Turn.text"],
        ),
    ],
)
def test_each_kind_of_offer_that_is_gone_is_a_loss(compare, path, text, lost):
    code, lines = compare(BEFORE, BEFORE | {path: text})

    assert code == 1
    assert sorted(_refused(lines)) == sorted(f"LOST {offer}: no line names it" for offer in lost)


def test_a_command_that_is_gone_is_lost_with_its_options(compare):
    _, lines = compare(BEFORE, BEFORE | {COMMANDS: ""})

    assert "LOST command run-topology: no line names it" in lines
    assert "LOST option run-topology root: no line names it" in lines


def test_a_line_names_what_is_gone(compare):
    ruling = '[[ruling]]\nline = "Removed"\n[ruling.now]\n"name Registration" = []\n'

    code, lines = compare(BEFORE, BEFORE | {FACE: '__all__ = ["Bus"]\n'}, ruling)

    assert code == 0
    assert lines[:2] == ['"Removed"', "    name Registration: gone"]


def test_a_topology_that_moved_is_compared_under_its_new_name(compare):
    code, lines = compare(BEFORE, _moved_to(DEBATE_CLASS), RENAMED)

    assert code == 0
    assert "    topology debate.debate_topology: topology debate.Debate" in lines


def test_a_parameter_with_a_successor_is_told_with_both_defaults(compare):
    _, lines = compare(BEFORE, _moved_to(DEBATE_CLASS), RENAMED)

    old = "parameter debate.debate_topology.max_rounds (3)"
    new = "parameter debate.Debate.rounds (4)"
    assert f"    {old}: {new}" in lines


def test_a_parameter_that_the_new_class_does_not_take_is_lost(compare):
    without_topic = DEBATE_CLASS.replace(", topic='tides'", "")

    code, lines = compare(BEFORE, _moved_to(without_topic), RENAMED)

    assert code == 1
    assert _refused(lines) == [
        "LOST parameter debate.debate_topology.topic: parameter debate.Debate.topic is not there"
    ]


@pytest.mark.parametrize(
    ("path", "old", "new", "told"),
    [
        (
            SCRIPT,
            '"arena"',
            '"other"',
            "option scripts/arena.py --image: 'arena' at {0}:1, 'other'",
        ),
        (
            COMMANDS,
            '"is_strict"',
            '"is_strict", default="yes"',
            "option run-topology --strict: no default at {0}:7, 'yes'",
        ),
        (
            OLD_DEBATE,
            "topic='tides'",
            "topic='cars'",
            "parameter debate.debate_topology.topic: 'tides' at {0}:6, 'cars'",
        ),
        (
            OLD_DEBATE,
            "max_rounds=3",
            "max_rounds",
            "parameter debate.debate_topology.max_rounds: 3 at {0}:6, no default",
        ),
    ],
)
def test_a_default_that_differs_is_told_with_both_places(compare, path, old, new, told):
    code, lines = compare(BEFORE, BEFORE | {path: BEFORE[path].replace(old, new)})

    (changed,) = _refused(lines)
    assert code == 1
    assert changed.startswith(f"CHANGED {told.format(path)} at {path}:")


@pytest.mark.parametrize(("default", "expected"), [("False", 0), ("True", 1)])
def test_a_flag_without_a_default_is_false(compare, default, expected):
    stated = BEFORE[COMMANDS].replace("is_flag=True", f"is_flag=True, default={default}")

    code, _ = compare(BEFORE, BEFORE | {COMMANDS: stated})

    assert code == expected


def test_a_default_is_compared_when_its_topology_has_moved(compare):
    code, lines = compare(BEFORE, _moved_to(DEBATE_CLASS.replace("tides", "cars")), RENAMED)

    (changed,) = _refused(lines)
    assert code == 1
    assert changed.startswith("CHANGED parameter debate.Debate.topic: 'tides' at ")


@pytest.mark.parametrize(("ruled", "expected"), [("cars", 0), ("ships", 1)])
def test_a_line_names_a_default_by_its_new_value(compare, ruled, expected):
    ruling = (
        '[[ruling]]\nline = "The topic changes"\n[ruling.defaults]\n'
        f'"parameter debate.debate_topology.topic" = "\'{ruled}\'"\n'
    )

    code, _ = compare(
        BEFORE, BEFORE | {OLD_DEBATE: BEFORE[OLD_DEBATE].replace("tides", "cars")}, ruling
    )

    assert code == expected


@pytest.mark.parametrize(
    ("after", "expected", "told"),
    [
        ("pace=1", 0, "    parameter debate.debate_topology.pace (1): new"),
        (
            "pace=2",
            1,
            "CHANGED parameter debate.debate_topology.pace: "
            "ruled 1, found parameter debate.debate_topology.pace (2)",
        ),
        (
            "tempo=1",
            1,
            "CHANGED parameter debate.debate_topology.pace: ruled 1, found nothing",
        ),
    ],
)
def test_a_new_parameter_is_as_its_line_says(compare, after, expected, told):
    ruling = (
        '[[ruling]]\nline = "A pace is new"\n[ruling.new]\n'
        '"parameter debate.debate_topology.pace" = "1"\n'
    )
    with_one_more = BEFORE[OLD_DEBATE].replace("*, ", f"*, {after}, ")

    code, lines = compare(BEFORE, BEFORE | {OLD_DEBATE: with_one_more}, ruling)

    assert code == expected
    assert told in lines


def test_a_commit_that_offers_nothing_is_refused(compare):
    code, lines = compare({"notes.txt": "no Python here\n"}, BEFORE)

    assert (code, lines) == (1, ["0 offers before, 0 changes named by a line above"])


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
