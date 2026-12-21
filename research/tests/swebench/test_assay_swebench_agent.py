# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Container agent — the parsing + edit logic (no Docker, no model)."""

import pytest

from research.swebench.container_agent import ContainerAgent, action_of, solve_in_container
from tests.support.model_call_stubs import Says

_SOURCE = "def f():\n    return 1\n"


class _Files:
    def __init__(self, **files):
        self.files = {name.replace("_py", ".py"): content for name, content in files.items()}
        self.commands = []

    def exec(self, command):
        self.commands.append(command)
        return (1, "x" * 700)

    def read_file(self, relpath):
        return self.files.get(relpath, "")

    def write_file(self, relpath, content):
        self.files[relpath] = content


def _edit(path, search, replace):
    return (
        f"ACTION: edit_file\nPATH: {path}\n"
        f"<<<<<<< SEARCH\n{search}\n=======\n{replace}\n>>>>>>> REPLACE"
    )


def _agent(files, *replies):
    agent = ContainerAgent(files, "the issue", "a.py")
    for reply in replies:
        agent.act(reply)
    return agent


@pytest.mark.parametrize(
    ("reply", "action"),
    [
        ("ACTION: read_file\nPATH: x.py", "read_file"),
        ("ACTION: DONE", "done"),
        (_edit("a.py", "old", "new"), "edit_file"),
        ("I would read the file", ""),
    ],
)
def test_the_action_of_a_reply_is_its_first_word_after_action(reply, action):
    assert action_of(reply) == action


def test_an_edit_is_written_and_the_file_is_shown_as_it_stands():
    files = _Files(a_py=_SOURCE)

    agent = _agent(files, _edit("a.py", "    return 1", "    return 2"))

    assert agent.log == ("edit_file a.py: applied",)
    assert files.files["a.py"] == "def f():\n    return 2\n"
    assert "# a.py\n```\ndef f():\n    return 2\n\n```" in agent.prompt()


@pytest.mark.parametrize(
    ("reply", "told"),
    [
        (_edit("a.py", "nonexistent", "x"), "SEARCH text not found"),
        (_edit("b.py", "    return 1", "x"), "b.py: file not found or empty"),
        ("ACTION: edit_file\nPATH: a.py", "malformed"),
    ],
)
def test_an_edit_that_does_not_fit_is_told_and_writes_nothing(reply, told):
    files = _Files(a_py=_SOURCE)

    agent = _agent(files, reply)

    assert told in agent.log[0]
    assert files.files == {"a.py": _SOURCE}


def test_a_failed_edit_shows_its_file_when_the_path_holds_the_word_applied():
    failed = _edit("applied.py", "nonexistent", "x")

    assert _SOURCE in _agent(_Files(applied_py=_SOURCE), failed).prompt()
    other = _edit("a.py", "nonexistent", "x")
    assert _SOURCE not in _agent(_Files(a_py=_SOURCE), other).prompt()


def test_a_read_file_is_shown_and_logged():
    agent = _agent(_Files(a_py=_SOURCE), "ACTION: read_file\nPATH: a.py")

    assert agent.log == ("read_file a.py (22 chars)",)
    assert _SOURCE in agent.prompt()


def test_two_reads_without_an_edit_bring_the_demand_for_one():
    read = "ACTION: read_file\nPATH: a.py"
    files = _Files(a_py=_SOURCE)

    assert "You have read enough" not in _agent(files, read).prompt()
    assert "You have read enough" in _agent(files, read, read).prompt()
    edited = _agent(files, read, read, _edit("a.py", "    return 1", "    return 2"))
    assert "You have read enough" not in edited.prompt()


def test_a_command_is_run_and_the_end_of_its_output_is_kept():
    files = _Files()

    agent = _agent(files, "ACTION: bash\nCMD: pytest -q ", "ACTION: bash")

    assert files.commands == ["pytest -q"]
    assert agent.log == (f"bash pytest -q (rc=1) -> {'x' * 600}", "bash: missing CMD")


def test_a_reply_without_an_action_is_logged_by_its_head():
    agent = _agent(_Files(), "y" * 100)

    assert agent.log == (f"unparseable (no ACTON:); head: {'y' * 80}",)


def test_a_leaking_instance_is_refused_before_a_container_starts():
    leaking = {"instance_id": "a__a-1", "FAIL_TO_PASS": ["tests/test_x.py::test_y"]}

    with pytest.raises(ValueError, match="a__a-1 is not firewall-screened"):
        solve_in_container(leaking, Says("ACTION: done"))
