# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Reads what a repository offers at a commit, from the text of its files."""

from __future__ import annotations

import ast
import io
import re
import subprocess
import tarfile
import tomllib
from collections.abc import Callable, Iterable, Iterator, Mapping, Sequence
from enum import StrEnum
from pathlib import Path
from typing import Any, NamedTuple

CLICK_PACKAGES = ("src/substrate/cli/", "src/substrate_command_line/", "command_line/")
SCRIPT_PLACES = ("scripts/", "research/scripts/", "server.py")
EXAMPLE_FOLDERS = ("src/substrate/examples/", "src/substrate/topologies/", "example_topologies/")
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
NO_DEFAULT = "no default"


class Kind(StrEnum):
    NAME = "name"
    COMMAND = "command"
    OPTION = "option"
    TOPOLOGY = "topology"
    PARAMETER = "parameter"
    STRUCT = "struct"
    FIELD = "field"
    VALUE = "value"
    TOOL = "tool"
    ROUTE = "route"
    APPLICATION = "application"
    INPUT = "input"


WITH_DEFAULT = frozenset({Kind.OPTION, Kind.PARAMETER, Kind.INPUT})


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
            if path.startswith(places) and path.endswith(".py")
        }

    def manifests(self, *places: str) -> dict[str, dict[str, Any]]:
        return {
            path: tomllib.loads(text)
            for path, text in self._texts.items()
            if path.startswith(places) and path.endswith(MANIFEST_SUFFIX)
        }


def sources_at(repository: Path, commit: str) -> Sources:
    listing = _git_output(repository, "ls-tree", "-r", "--name-only", "-z", commit).decode()
    paths = [path for path in listing.split("\0") if path.endswith((".py", MANIFEST_SUFFIX))]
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
    groups = _group_names(modules)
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
    for command, place in _calls_of("command", decorators):
        given = _strings_given(command)
        own_name = given[0] if given else function_name.replace("_", "-")
        group = groups.get(ast.unparse(command.func).removesuffix(".command"), "")
        name = f"{group} {own_name}".lstrip()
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
    for path, module in sources.modules(*SCRIPT_PLACES).items():
        for call, place in _calls_of("add_argument", _expressions(path, module)):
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
                written = NO_DEFAULT if member.value is None else ast.unparse(member.value)
                yield Declaration(field, f"{path}:{member.lineno}", written)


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


def _expressions(path: str, node: ast.AST) -> Iterator[Located]:
    return (Located(path, one) for one in ast.walk(node) if isinstance(one, ast.expr))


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
    session_tools,
    tool_arguments,
    session_events,
    applications,
    server_routes,
)


def offers_of(sources: Sources) -> dict[Offer, Declaration]:
    return {declared.offer: declared for read in READERS for declared in read(sources)}
