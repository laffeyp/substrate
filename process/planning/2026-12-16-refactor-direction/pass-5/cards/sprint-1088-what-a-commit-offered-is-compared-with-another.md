---
id: 1088
status: pending
phase: 5
pass_kind: functional
---

# Sprint 1088 — what one commit offered is compared with another

## scope

`scripts/compare_offers.py` reads two commits of a repository from git, lists what the first offered and the second does not, and puts each beside the line of the plan that names the change. It exits 1 for anything no line names.

## prerequisites

- 308, 309 (leave the other scripts of the folder, whose form this one has)
- 324 (every code is on for `scripts/` and `tests/`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `process/planning/2026-12-16-refactor-direction/PLAN-2026-12-16-refactor-direction-r4.md`, "Pass 5", its gate
- `scripts/diff_regenerated_records.py`, which also reads a commit from git
- `tests/scripts/test_format_staged.py`, which also makes a repository for a test

## signal contract

### Emits

- none; a script outside the runtime

### Consumes

- the files under `context_files`

### Invariants

- The script writes nothing, and runs no code of either commit: it reads the source text.

## artifact contract

### Files created

- `scripts/compare_offers.py`
- `tests/scripts/test_compare_offers.py`

### Files modified

- none

### Edits

1. **`scripts/compare_offers.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists what a repository offered at one commit and does not offer at another.

Usage:
    uv run python scripts/compare_offers.py BEFORE AFTER CHANGES [--repository FOLDER]

BEFORE and AFTER are commits of the repository in FOLDER, which is the current one if left out. An
offer is a public name of `substrate`, a command or one of its options, an example topology or one
of its parameters, and a Struct of an example topology, such as an event, or one of its fields. They
are read from the source text, so nothing of either commit is run.

CHANGES is a TOML file of rulings. Each has a `line`, the words that name the change; a table
`moved` from an old dotted name to the new one, which holds for every name under it; and a table
`now` from an offer to the offers that took its place, an empty list where nothing did.

It prints each offer that is gone or has another name under the line that names the change. It exits
1 for one that no line names, for a successor that AFTER does not offer, and when BEFORE offers
nothing.
"""

from __future__ import annotations

import argparse
import ast
import io
import subprocess
import sys
import tarfile
import tomllib
from collections import defaultdict
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

CLICK_PACKAGES = ("src/substrate/cli/", "src/substrate_command_line/")
SCRIPT_FOLDERS = ("scripts/", "research/scripts/")
EXAMPLE_FOLDERS = ("src/substrate/examples/", "src/substrate/topologies/", "example_topologies/")


class Kind(StrEnum):
    NAME = "name"
    COMMAND = "command"
    OPTION = "option"
    TOPOLOGY = "topology"
    PARAMETER = "parameter"
    STRUCT = "struct"
    FIELD = "field"


class Offer(NamedTuple):
    kind: Kind
    name: str

    @classmethod
    def from_text(cls, text: str) -> Offer:
        kind, _, name = text.partition(" ")
        return cls(Kind(kind), name)

    def __str__(self) -> str:
        return f"{self.kind} {self.name}"


class Sources:
    def __init__(self, texts: Mapping[str, str]) -> None:
        self._texts = texts

    def modules(self, *places: str) -> dict[str, ast.Module]:
        return {
            path: ast.parse(text, path)
            for path, text in self._texts.items()
            if path.startswith(places)
        }


def sources_at(repository: Path, commit: str) -> Sources:
    listing = _git_output(repository, "ls-tree", "-r", "--name-only", "-z", commit).decode()
    paths = [path for path in listing.split("\0") if path.endswith(".py")]
    if not paths:
        return Sources({})
    archive = _git_output(repository, "archive", "--format=tar", commit, "--", *paths)
    with tarfile.open(fileobj=io.BytesIO(archive)) as files:
        opened = ((member.name, files.extractfile(member)) for member in files)
        return Sources({name: file.read().decode() for name, file in opened if file is not None})


def _git_output(repository: Path, *arguments: str) -> bytes:
    command = ["git", "-C", str(repository), *arguments]
    return subprocess.run(command, check=True, stdout=subprocess.PIPE).stdout


def public_names(sources: Sources) -> Iterator[Offer]:
    for module in sources.modules("src/substrate/__init__.py").values():
        for statement in module.body:
            if isinstance(statement, ast.Assign) and _assigned_name(statement) == "__all__":
                for name in ast.literal_eval(statement.value):
                    yield Offer(Kind.NAME, name)


def click_commands(sources: Sources) -> Iterator[Offer]:
    modules = sources.modules(*CLICK_PACKAGES).values()
    shared = {
        _assigned_name(statement): statement.value
        for module in modules
        for statement in module.body
        if isinstance(statement, ast.Assign)
    }
    for module in modules:
        for function in ast.walk(module):
            if isinstance(function, ast.FunctionDef):
                decorators = [
                    shared.get(ast.unparse(decorator), decorator)
                    for decorator in function.decorator_list
                ]
                yield from _command_offers(function.name, decorators)


def _command_offers(function_name: str, decorators: Sequence[ast.expr]) -> Iterator[Offer]:
    for command in _calls_of("command", decorators):
        given = _strings_given(command)
        name = given[0] if given else function_name.replace("_", "-")
        yield Offer(Kind.COMMAND, name)
        for argument in _calls_of("argument", decorators):
            yield Offer(Kind.OPTION, f"{name} {_strings_given(argument)[0]}")
        for option in _calls_of("option", decorators):
            for spelling in _strings_given(option):
                if spelling.startswith("-"):
                    yield Offer(Kind.OPTION, f"{name} {spelling}")


def script_options(sources: Sources) -> Iterator[Offer]:
    for path, module in sources.modules(*SCRIPT_FOLDERS).items():
        for call in _calls_of("add_argument", ast.walk(module)):
            for spelling in _strings_given(call):
                yield Offer(Kind.OPTION, f"{path} {spelling}")


def example_topologies(sources: Sources) -> Iterator[Offer]:
    modules = [
        (_example_of(path, folder), module)
        for folder in EXAMPLE_FOLDERS
        for path, module in sources.modules(folder).items()
    ]
    topologies = _topology_names(module for _, module in modules)
    for example, module in modules:
        for statement in module.body:
            if isinstance(statement, ast.ClassDef):
                yield from _class_offers(example, statement, topologies)
            elif isinstance(statement, ast.FunctionDef):
                yield from _function_offers(example, statement, topologies)


def _example_of(path: str, folder: str) -> str:
    return Path(path.removeprefix(folder)).parts[0].removesuffix(".py")


def _topology_names(modules: Iterable[ast.Module]) -> set[str]:
    classes = [
        statement
        for module in modules
        for statement in module.body
        if isinstance(statement, ast.ClassDef)
    ]
    names = {"Topology", "Fragment"}
    while derived := {one.name for one in classes if _base_names(one) & names} - names:
        names |= derived
    return names


def _class_offers(example: str, declared: ast.ClassDef, topologies: set[str]) -> Iterator[Offer]:
    name = f"{example}.{declared.name}"
    if declared.name in topologies:
        yield Offer(Kind.TOPOLOGY, name)
        for member in declared.body:
            if isinstance(member, ast.FunctionDef) and member.name == "__init__":
                yield from _parameters(name, member)
    if "Struct" in _base_names(declared):
        yield Offer(Kind.STRUCT, name)
        for member in declared.body:
            if isinstance(member, ast.AnnAssign):
                yield Offer(Kind.FIELD, f"{name}.{ast.unparse(member.target)}")


def _function_offers(
    example: str, declared: ast.FunctionDef, topologies: set[str]
) -> Iterator[Offer]:
    returned = "" if declared.returns is None else ast.unparse(declared.returns)
    if returned in topologies and not declared.name.startswith("_"):
        yield Offer(Kind.TOPOLOGY, f"{example}.{declared.name}")
        yield from _parameters(f"{example}.{declared.name}", declared)


def _parameters(owner: str, function: ast.FunctionDef) -> Iterator[Offer]:
    given = function.args
    for parameter in (*given.posonlyargs, *given.args, *given.kwonlyargs):
        if parameter.arg != "self":
            yield Offer(Kind.PARAMETER, f"{owner}.{parameter.arg}")


def _base_names(declared: ast.ClassDef) -> set[str]:
    return {ast.unparse(base) for base in declared.bases}


def _assigned_name(statement: ast.Assign) -> str:
    return ast.unparse(statement.targets[0])


def _calls_of(name: str, nodes: Iterable[ast.AST]) -> Iterator[ast.Call]:
    for node in nodes:
        if isinstance(node, ast.Call) and ast.unparse(node.func).rsplit(".", 1)[-1] == name:
            yield node


def _strings_given(call: ast.Call) -> list[str]:
    constants = (given.value for given in call.args if isinstance(given, ast.Constant))
    return [value for value in constants if isinstance(value, str)]


READERS: tuple[Callable[[Sources], Iterator[Offer]], ...] = (
    public_names,
    click_commands,
    script_options,
    example_topologies,
)


def offers_of(sources: Sources) -> frozenset[Offer]:
    return frozenset(offer for read in READERS for offer in read(sources))


class Change(NamedTuple):
    line: str
    successors: frozenset[Offer]


class Changes:
    def __init__(
        self, moved: Mapping[str, tuple[str, str]], replaced: Mapping[Offer, Change]
    ) -> None:
        self._moved = moved
        self._replaced = replaced

    @classmethod
    def from_toml(cls, text: str) -> Changes:
        moved: dict[str, tuple[str, str]] = {}
        replaced: dict[Offer, Change] = {}
        for ruling in tomllib.loads(text)["ruling"]:
            line = ruling["line"]
            for old, new in ruling.get("moved", {}).items():
                moved[old] = (new, line)
            for gone, successors in ruling.get("now", {}).items():
                offers = frozenset(Offer.from_text(successor) for successor in successors)
                replaced[Offer.from_text(gone)] = Change(line, offers)
        return cls(moved, replaced)

    def change_of(self, gone: Offer) -> Change | None:
        moved = self._moved_offer(gone)
        if moved is None:
            return self._replaced.get(gone)
        (renamed,) = moved.successors
        return self._replaced.get(renamed, moved)

    def _moved_offer(self, gone: Offer) -> Change | None:
        for old, (new, line) in self._moved.items():
            if gone.name == old or gone.name.startswith(f"{old}."):
                renamed = Offer(gone.kind, new + gone.name.removeprefix(old))
                return Change(line, frozenset({renamed}))
        return None


class Comparison:
    def __init__(self, before: frozenset[Offer], after: frozenset[Offer], changes: Changes) -> None:
        self._count_before = len(before)
        self._named: defaultdict[str, list[str]] = defaultdict(list)
        self._lost: list[str] = []
        for gone in sorted(before - after):
            change = changes.change_of(gone)
            if change is None:
                self._lost.append(f"{gone}: no line names it")
            elif missing := change.successors - after:
                self._lost.append(f"{gone}: {_listed(missing)} is not there")
            else:
                successor = _listed(change.successors) or "gone"
                self._named[change.line].append(f"{gone}: {successor}")

    @property
    def is_nothing_lost(self) -> bool:
        return self._count_before > 0 and not self._lost

    def report(self) -> Iterator[str]:
        for line, changed in self._named.items():
            yield f'"{line}"'
            yield from (f"    {change}" for change in changed)
        named = sum(len(changed) for changed in self._named.values())
        yield f"{self._count_before} offers before, {named} changed by a line above"
        yield from (f"LOST {lost}" for lost in self._lost)


def _listed(offers: Iterable[Offer]) -> str:
    return ", ".join(str(offer) for offer in sorted(offers))


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("before", metavar="BEFORE")
    parser.add_argument("after", metavar="AFTER")
    parser.add_argument("changes", metavar="CHANGES", type=Path)
    parser.add_argument("--repository", type=Path, default=Path(), metavar="FOLDER")
    given = parser.parse_args(argv)
    comparison = Comparison(
        offers_of(sources_at(given.repository, given.before)),
        offers_of(sources_at(given.repository, given.after)),
        Changes.from_toml(given.changes.read_text(encoding="utf-8")),
    )
    for line in comparison.report():
        print(line)
    return 0 if comparison.is_nothing_lost else 1


if __name__ == "__main__":
    sys.exit(main())
```

2. **`tests/scripts/test_compare_offers.py`**, new:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that what one commit offered and another does not is told, and named or refused."""

import subprocess

import pytest

from scripts.compare_offers import main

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
DEBATE_CLASS = (
    "class Turn(Struct, frozen=True):\n    speaker: int\n    text: str\n\n\n"
    "class Conversation(Topology): ...\n\n\n"
    "class Debate(Conversation):\n    def __init__(self, *, rounds=3, topic='tides'): ...\n"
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

    def run(before, after, changes="ruling = []\n"):
        rulings = tmp_path / "changes.toml"
        rulings.write_text(changes)
        commits = [repository.commit(before), repository.commit(after)]
        code = main([*commits, str(rulings), "--repository", str(folder)])
        return code, capsys.readouterr().out.splitlines()

    return run


def _lost(lines):
    return [line.removeprefix("LOST ") for line in lines if line.startswith("LOST ")]


def test_the_same_offers_are_no_loss(compare):
    assert compare(BEFORE, BEFORE) == (0, ["13 offers before, 0 changed by a line above"])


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
    assert sorted(_lost(lines)) == sorted(f"{offer}: no line names it" for offer in lost)


def test_a_command_that_is_gone_is_lost_with_its_options(compare):
    _, lines = compare(BEFORE, BEFORE | {COMMANDS: ""})

    assert "command run-topology: no line names it" in _lost(lines)
    assert "option run-topology root: no line names it" in _lost(lines)


def test_a_line_names_what_is_gone(compare):
    ruling = '[[ruling]]\nline = "Removed"\n[ruling.now]\n"name Registration" = []\n'

    code, lines = compare(BEFORE, BEFORE | {FACE: '__all__ = ["Bus"]\n'}, ruling)

    assert code == 0
    assert lines[:2] == ['"Removed"', "    name Registration: gone"]


def test_a_topology_that_moved_is_compared_under_its_new_name(compare):
    after = {path: text for path, text in BEFORE.items() if path != OLD_DEBATE}

    code, lines = compare(BEFORE, after | {NEW_DEBATE: DEBATE_CLASS}, RENAMED)

    assert code == 0
    assert "    topology debate.debate_topology: topology debate.Debate" in lines
    assert (
        "    parameter debate.debate_topology.max_rounds: parameter debate.Debate.rounds" in lines
    )


def test_a_parameter_that_the_new_class_does_not_take_is_lost(compare):
    without_topic = DEBATE_CLASS.replace(", topic='tides'", "")
    after = {path: text for path, text in BEFORE.items() if path != OLD_DEBATE}

    code, lines = compare(BEFORE, after | {NEW_DEBATE: without_topic}, RENAMED)

    assert code == 1
    assert _lost(lines) == [
        "parameter debate.debate_topology.topic: parameter debate.Debate.topic is not there"
    ]


def test_a_commit_that_offers_nothing_is_refused(compare):
    code, lines = compare({"notes.txt": "no Python here\n"}, BEFORE)

    assert (code, lines) == (1, ["0 offers before, 0 changed by a line above"])
```

3. The format: `uv run --locked --extra dev --python 3.12 ruff format scripts/compare_offers.py tests/scripts/test_compare_offers.py`.

### Content assertions

- `grep -q "^READERS: tuple" scripts/compare_offers.py`
- The program finds the options of the one command whose options stand in another module, and loses nothing between a commit and itself:

```
uv run --locked --extra dev --python 3.12 python -c '
from pathlib import Path
from scripts.compare_offers import Kind, Offer, offers_of, sources_at
offers = offers_of(sources_at(Path("."), "pass1-before-build"))
for text in ("name Registration", "command run", "option run --tail", "option inspect --between",
             "topology debate.debate_topology", "parameter best_of_n.best_of_n_fragment.draft_body",
             "field tool_loop.ToolCall.origin", "option scripts/agent_arena.py --image"):
    assert Offer.from_text(text) in offers, text
assert {offer.kind for offer in offers} == set(Kind)
'
```

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff check --isolated --line-length 100 --target-version py312 --select N999,N818,D100,D104,D400,E402,PLC0415,F401,F841,ERA001,FBT001,SLF001,RUF012,ANN401,B006,N801,N802,N806,PLW0603,E722,BLE001,S110,B904,SIM115,RUF006,ASYNC210,ASYNC230,ASYNC251,PT011 scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check scripts/compare_offers.py tests/scripts/test_compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 mypy --strict scripts/compare_offers.py` returns 0
- `uv run --locked --extra dev --python 3.12 python scripts/strip_comments.py --check` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/scripts/test_compare_offers.py tests/test_structure.py` returns 0

## observation contract

The tests make a repository of two commits for each case, run the program on it, and read its exit code and what it prints.

## rules

- 12: `ast`, `tarfile`, `tomllib` and `argparse` of the standard library read everything, and `git archive` gives all the files of a commit in one call.
- 13: a table of readers, `READERS`, one for each kind of offer (Strategy); a repository that has none of a kind gives none.
- 16: an offer has a kind out of a fixed set, and a ruling is turned into its type where the file is read.
- 18: git and the file of rulings are read in `main` and `sources_at`; the readers and the comparison take values.
- 21: each test gives two commits and asks what is told of them.

## done criteria

Anything the first commit offered and the second does not is printed, and the exit code is 0 only when a line names each.

## notes

A command declared with `@main.command()` and one declared with `@click.command()` read alike, because the last part of the call's name is compared. `tail_option` and the two beside it stand in `utils.py` and decorate by their name, so the decorators of every module of the package are looked up.

The defaults of parameters and options are not compared; the gate of the plan asks for the names.

`writer-closing-b` may add the readers of the app's routes and of the tools of a session to `READERS`, with a kind for each. An old reader gives nothing for a repository that has none of its folders.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
