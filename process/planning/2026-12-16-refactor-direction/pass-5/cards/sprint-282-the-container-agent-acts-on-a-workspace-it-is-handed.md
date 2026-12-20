---
id: 282
status: pending
phase: 5
pass_kind: architecture
---

# Sprint 282 — the container agent acts on a workspace it is handed

## scope

`ContainerAgent` keeps what the loop knows between turns, the open file, the log and the reads since the last edit, and carries out the action a reply asks for on the workspace it is handed. `solve_in_container` starts the container and asks the model. The tests use the agent's public methods.

## prerequisites

- 014 (changes the imports of these files)
- 264 (writes `without_graded_tests`)

## context_files

- `../standards/python-form.md`, rules 13, 15, 18 and 21
- `../sdd-kit-3/AGENTS.md`
- `research/swebench/container_agent.py`
- `research/swebench/container.py`
- `research/tests/swebench/test_assay_swebench_agent.py`

## signal contract

### Emits

- none — behavior-preserving

### Consumes

- the files under `context_files`

### Invariants

- `solve_in_container` takes `instance`, `responder`, `max_steps` and `verbose`, as today, and refuses an instance that is not screened with the same `ValueError`.
- The prompt is the same, letter for letter, and so is every line of the log.
- The actions are `read_file`, `edit_file`, `bash` and `done`, in any case of letters.
- After two reads without an edit the prompt demands an edit.
- An edit whose note holds the word `applied` opens its file and sets the count of reads to 0, also where the word stands in the path of an edit that failed.

## artifact contract

### Files created

- none

### Files modified

- `research/swebench/container_agent.py`
- `research/tests/swebench/test_assay_swebench_agent.py`

### Edits

1. **`research/swebench/container_agent.py`**, the whole file. New:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A read, edit and bash agent loop that solves a SWE-bench instance inside its live container."""

from __future__ import annotations

import asyncio
import re
from typing import Any, Protocol

from research.swebench.container import ContainerWorkspace
from research.swebench.solver.firewall import firewall_check
from research.swebench.workspace import graded_test_files
from substrate_language_models.model_call import ModelRequest, Responder

_ACTION = re.compile(r"ACTION:\s*(\w+)", re.IGNORECASE)
_PATH = re.compile(r"PATH:\s*(\S+)", re.IGNORECASE)
_CMD = re.compile(r"CMD:\s*(.+)")
_EDIT = re.compile(r"<<<<<<< SEARCH\n(.*?)\n=======\n(.*?)\n>>>>>>> REPLACE", re.DOTALL)

_MAX_VIEW = 16000
_SHOWN_ACTIONS = 8
_SHOWN_OUTPUT = 600
_READS_BEFORE_AN_EDIT = 2

DONE = "done"


class Workspace(Protocol):
    def exec(self, command: str) -> tuple[int, str]: ...

    def read_file(self, relpath: str) -> str: ...

    def write_file(self, relpath: str, content: str) -> None: ...


def action_of(reply: str) -> str:
    named = _ACTION.search(reply)
    return named.group(1).lower() if named else ""


class ContainerAgent:
    def __init__(self, workspace: Workspace, issue: str, skeleton: str) -> None:
        self._workspace = workspace
        self._issue = issue
        self._skeleton = skeleton
        self._view: tuple[str, str] | None = None
        self._log: list[str] = []
        self._reads_since_edit = 0
        self._actions = {
            "read_file": self._read_file,
            "edit_file": self._edit_file,
            "bash": self._bash,
        }

    @property
    def log(self) -> tuple[str, ...]:
        return tuple(self._log)

    def act(self, reply: str) -> None:
        carry_out = self._actions.get(action_of(reply), self._unparseable)
        self._log.append(carry_out(reply))

    def prompt(self) -> str:
        return (
            "You are fixing a bug in a checked-out repository. Output EXACTLY ONE action per turn, NOTHING else, "
            f"starting with `ACTION:`. {self._demand()}"
            "ACTION: read_file\nPATH: <repo path>\n\n"
            "ACTION: edit_file\nPATH: <repo path>\n<<<<<<< SEARCH\n<exact lines copied from the file above>\n"
            "=======\n<replacement lines>\n>>>>>>> REPLACE\n\n"
            "ACTION: bash\nCMD: <shell, e.g. run a test>\n\nACTION: done\n\n"
            f"## issue\n{self._issue}\n\n## repository files\n{self._skeleton}\n\n"
            f"## file you are viewing\n{self._viewing()}\n\n"
            f"## recent actions\n{self._recent_actions()}\n\nYour next action:"
        )

    def _demand(self) -> str:
        if self._view is not None and self._reads_since_edit >= _READS_BEFORE_AN_EDIT:
            return (
                "You have read enough. Output an `ACTION: edit_file` for the file you are viewing NOW — a "
                "SEARCH/REPLACE that fixes the issue. Do NOT read_file again.\n\n"
            )
        return "Once you have read the relevant file, EDIT it — do not keep re-reading.\n"

    def _viewing(self) -> str:
        if self._view is None:
            return "(no file open yet — read_file one first)"
        path, content = self._view
        return f"# {path}\n```\n{content[:_MAX_VIEW]}\n```"

    def _recent_actions(self) -> str:
        return "\n".join(self._log[-_SHOWN_ACTIONS:]) or "(none yet)"

    def _read_file(self, reply: str) -> str:
        named = _PATH.search(reply)
        path = named.group(1) if named else ""
        content = self._workspace.read_file(path) if path else ""
        self._view = (path, content)
        self._reads_since_edit += 1
        return f"read_file {path} ({len(content)} chars)"

    def _edit_file(self, reply: str) -> str:
        named, edit = _PATH.search(reply), _EDIT.search(reply)
        if named is None or edit is None:
            return "edit_file: malformed (need PATH + a SEARCH/REPLACE block)"
        path = named.group(1)
        note = self._replace_in(path, *edit.groups())
        if "applied" in note:
            self._view = (path, self._workspace.read_file(path))
            self._reads_since_edit = 0
        return note

    def _replace_in(self, path: str, search: str, replace: str) -> str:
        content = self._workspace.read_file(path)
        if not content:
            return f"edit_file {path}: file not found or empty"
        if search not in content:
            return f"edit_file {path}: SEARCH text not found (copy the exact current lines)"
        self._workspace.write_file(path, content.replace(search, replace, 1))
        return f"edit_file {path}: applied"

    def _bash(self, reply: str) -> str:
        named = _CMD.search(reply)
        if named is None:
            return "bash: missing CMD"
        command = named.group(1).strip()
        returncode, output = self._workspace.exec(command)
        return f"bash {command} (rc={returncode}) -> {output[-_SHOWN_OUTPUT:]}"

    def _unparseable(self, reply: str) -> str:
        return f"unparseable (no ACTON:); head: {reply[:80]}"


def solve_in_container(
    instance: dict[str, Any], responder: Responder, *, max_steps: int = 8, verbose: bool = False
) -> str:
    is_screened, reason = firewall_check(instance)
    if not is_screened:
        raise ValueError(
            f"instance {instance.get('instance_id')} is not firewall-screened: {reason}"
        )
    with ContainerWorkspace(instance["instance_id"]) as workspace:
        _, skeleton = workspace.exec("git ls-files | head -400")
        agent = ContainerAgent(workspace, str(instance["problem_statement"]), skeleton)
        for step in range(max_steps):
            reply = asyncio.run(responder.respond(ModelRequest(prompt=agent.prompt()))).text
            action = action_of(reply)
            if verbose:
                print(f"  [step {step}] action={action or '(none)'} | {reply[:90]!r}", flush=True)
            if action == DONE:
                break
            agent.act(reply)
        graded = graded_test_files(str(instance.get("test_patch", "")))
        return workspace.diff(drop_files=frozenset(graded))


__all__ = ["DONE", "ContainerAgent", "Workspace", "action_of", "solve_in_container"]
```

2. **`research/tests/swebench/test_assay_swebench_agent.py`**, the whole file. New:

```python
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
```

### Content assertions

- `sh -c '! git grep -nE "import.*(_ACTION|_apply_edit|_SR)" -- research'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check research/swebench/container_agent.py research/tests/swebench/test_assay_swebench_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check research/swebench/container_agent.py research/tests/swebench/test_assay_swebench_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 research/swebench/container_agent.py research/tests/swebench/test_assay_swebench_agent.py` returns 0
- `uv run --locked --extra dev --python 3.12 pytest research/tests/swebench` returns 0

## observation contract

The tests give the agent each kind of reply and read its log, its prompt and the files.

## rules

- 12: `Responder` is the type of a model, where the module declared it again.
- 13: the action is found in a table, where a chain of tests stood.
- 15: what the loop keeps between turns, and the steps that change it, are one class.
- 18: the agent is handed its workspace, so it runs without Docker.
- 21: the tests read three patterns and a function by their private names.

## done criteria

Every action of the agent is tested without a container.

## notes

An edit counts as done when its note holds the word `applied`, as today. So a failed edit of a file whose path holds that word opens the file and sets the count of reads to 0. The card keeps this, a test shows it, and the deck reports it.

`ACTON` stands in the log today, and the model reads it, so it stays.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] One module and its test, one concept.
