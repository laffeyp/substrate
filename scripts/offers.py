# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads what a repository offers at a commit, from the text of its files."""

from __future__ import annotations

import ast
import io
import subprocess
import tarfile
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import NamedTuple

CLICK_PACKAGES = ("src/substrate/cli/", "src/substrate_command_line/")
SCRIPT_FOLDERS = ("scripts/", "research/scripts/")
EXAMPLE_FOLDERS = ("src/substrate/examples/", "src/substrate/topologies/", "example_topologies/")
NO_DEFAULT = "no default"


class Kind(StrEnum):
    NAME = "name"
    COMMAND = "command"
    OPTION = "option"
    TOPOLOGY = "topology"
    PARAMETER = "parameter"
    STRUCT = "struct"
    FIELD = "field"


WITH_DEFAULT = frozenset({Kind.OPTION, Kind.PARAMETER})


class Offer(NamedTuple):
    kind: Kind
    name: str

    @classmethod
    def from_text(cls, text: str) -> Offer:
        kind, _, name = text.partition(" ")
        return cls(Kind(kind), name)

    def to_text(self) -> str:
        return f"{self.kind} {self.name}"


class Declaration(NamedTuple):
    offer: Offer
    place: str
    default: str = NO_DEFAULT

    def to_text(self) -> str:
        if self.offer.kind in WITH_DEFAULT:
            return f"{self.offer.to_text()} ({self.default})"
        return self.offer.to_text()


class Located(NamedTuple):
    path: str
    node: ast.expr

    @property
    def place(self) -> str:
        return f"{self.path}:{self.node.lineno}"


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


def public_names(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules("src/substrate/__init__.py").items():
        for statement in module.body:
            if isinstance(statement, ast.Assign) and _assigned_name(statement) == "__all__":
                for name in ast.literal_eval(statement.value):
                    yield Declaration(Offer(Kind.NAME, name), f"{path}:{statement.lineno}")


def click_commands(sources: Sources) -> Iterator[Declaration]:
    modules = sources.modules(*CLICK_PACKAGES)
    shared = {
        _assigned_name(statement): Located(path, statement.value)
        for path, module in modules.items()
        for statement in module.body
        if isinstance(statement, ast.Assign)
    }
    for path, module in modules.items():
        for function in ast.walk(module):
            if isinstance(function, ast.FunctionDef):
                decorators = [
                    shared.get(ast.unparse(decorator), Located(path, decorator))
                    for decorator in function.decorator_list
                ]
                yield from _command_declarations(function.name, decorators)


def _command_declarations(
    function_name: str, decorators: Sequence[Located]
) -> Iterator[Declaration]:
    for command, place in _calls_of("command", decorators):
        given = _strings_given(command)
        name = given[0] if given else function_name.replace("_", "-")
        yield Declaration(Offer(Kind.COMMAND, name), place)
        for argument, argument_place in _calls_of("argument", decorators):
            offer = Offer(Kind.OPTION, f"{name} {_strings_given(argument)[0]}")
            yield Declaration(offer, argument_place, _default_given(argument))
        for option, option_place in _calls_of("option", decorators):
            for spelling in _strings_given(option):
                if spelling.startswith("-"):
                    offer = Offer(Kind.OPTION, f"{name} {spelling}")
                    yield Declaration(offer, option_place, _default_given(option))


def script_options(sources: Sources) -> Iterator[Declaration]:
    for path, module in sources.modules(*SCRIPT_FOLDERS).items():
        expressions = (node for node in ast.walk(module) if isinstance(node, ast.expr))
        located = (Located(path, expression) for expression in expressions)
        for call, place in _calls_of("add_argument", located):
            for spelling in _strings_given(call):
                offer = Offer(Kind.OPTION, f"{path} {spelling}")
                yield Declaration(offer, place, _default_given(call))


def example_topologies(sources: Sources) -> Iterator[Declaration]:
    modules = {
        path: (_example_of(path, folder), module)
        for folder in EXAMPLE_FOLDERS
        for path, module in sources.modules(folder).items()
    }
    topologies = _topology_names(module for _, module in modules.values())
    for path, (example, module) in modules.items():
        for statement in module.body:
            if isinstance(statement, ast.ClassDef | ast.FunctionDef):
                name = f"{example}.{statement.name}"
                if isinstance(statement, ast.ClassDef):
                    yield from _class_declarations(path, name, statement, topologies)
                elif _returns_one_of(topologies, statement):
                    yield Declaration(Offer(Kind.TOPOLOGY, name), f"{path}:{statement.lineno}")
                    yield from _parameters(path, name, statement)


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


def _returns_one_of(topologies: set[str], function: ast.FunctionDef) -> bool:
    if function.returns is None or function.name.startswith("_"):
        return False
    return ast.unparse(function.returns) in topologies


def _class_declarations(
    path: str, name: str, declared: ast.ClassDef, topologies: set[str]
) -> Iterator[Declaration]:
    place = f"{path}:{declared.lineno}"
    if declared.name in topologies:
        yield Declaration(Offer(Kind.TOPOLOGY, name), place)
        for member in declared.body:
            if isinstance(member, ast.FunctionDef) and member.name == "__init__":
                yield from _parameters(path, name, member)
    if "Struct" in _base_names(declared):
        yield Declaration(Offer(Kind.STRUCT, name), place)
        for member in declared.body:
            if isinstance(member, ast.AnnAssign):
                field = Offer(Kind.FIELD, f"{name}.{ast.unparse(member.target)}")
                yield Declaration(field, f"{path}:{member.lineno}")


def _parameters(path: str, owner: str, function: ast.FunctionDef) -> Iterator[Declaration]:
    given = function.args
    by_place = [*given.posonlyargs, *given.args]
    required = [None] * (len(by_place) - len(given.defaults))
    defaults = [*required, *given.defaults, *given.kw_defaults]
    for parameter, default in zip([*by_place, *given.kwonlyargs], defaults, strict=True):
        if parameter.arg != "self":
            offer = Offer(Kind.PARAMETER, f"{owner}.{parameter.arg}")
            written = NO_DEFAULT if default is None else ast.unparse(default)
            yield Declaration(offer, f"{path}:{parameter.lineno}", written)


def _base_names(declared: ast.ClassDef) -> set[str]:
    return {ast.unparse(base) for base in declared.bases}


def _assigned_name(statement: ast.Assign) -> str:
    return ast.unparse(statement.targets[0])


def _calls_of(name: str, located: Iterable[Located]) -> Iterator[tuple[ast.Call, str]]:
    for one in located:
        call = one.node
        if isinstance(call, ast.Call) and ast.unparse(call.func).rsplit(".", 1)[-1] == name:
            yield call, one.place


def _strings_given(call: ast.Call) -> list[str]:
    constants = (given.value for given in call.args if isinstance(given, ast.Constant))
    return [value for value in constants if isinstance(value, str)]


def _default_given(call: ast.Call) -> str:
    written = {given.arg: ast.unparse(given.value) for given in call.keywords}
    return written.get("default", "False" if written.get("is_flag") == "True" else NO_DEFAULT)


READERS: tuple[Callable[[Sources], Iterator[Declaration]], ...] = (
    public_names,
    click_commands,
    script_options,
    example_topologies,
)


def offers_of(sources: Sources) -> dict[Offer, Declaration]:
    return {declared.offer: declared for read in READERS for declared in read(sources)}
