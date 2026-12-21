# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists what a repository offered at one commit and does not offer, or offers changed, at another.

Usage:
    uv run python scripts/compare_offers.py BEFORE AFTER CHANGES [--repository FOLDER]

BEFORE and AFTER are commits of the repository in FOLDER, which is the current one if left out. An
offer is a public name of `substrate`, a command or one of its options, an example topology or one
of its parameters, and a Struct of an example topology, such as an event, or one of its fields. They
are read from the source text, so nothing of either commit is run. An option and a parameter have a
default, which is compared as it is written.

CHANGES is a TOML file of rulings. Each has a `line`, the words that name the change; a table
`moved` from an old dotted name to the new one, which holds for every name under it; a table `now`
from an offer to the offers that took its place, an empty list where nothing did; a table `defaults`
from an offer of AFTER to the default it has there; and a table `new` like it, for an offer that has
no like in BEFORE.

It prints each change under the line that names it, with both defaults where an option or a
parameter has a successor. A line that begins with LOST is an offer that is gone and that no line
names, or whose successor AFTER does not offer. One that begins with CHANGED is a default that
differs and that no line names, with the place of both, or a new offer that is not as its line says.
It exits 1 for either, and when BEFORE offers nothing.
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


class Change(NamedTuple):
    line: str
    successors: frozenset[Offer]


class Changes:
    def __init__(
        self,
        moved: Mapping[str, tuple[str, str]],
        replaced: Mapping[Offer, Change],
        defaults: Mapping[tuple[Offer, str], str],
        new: Mapping[tuple[Offer, str], str],
    ) -> None:
        self._moved = moved
        self._replaced = replaced
        self._defaults = defaults
        self.new = new

    @classmethod
    def from_toml(cls, text: str) -> Changes:
        moved: dict[str, tuple[str, str]] = {}
        replaced: dict[Offer, Change] = {}
        defaults: dict[tuple[Offer, str], str] = {}
        new_offers: dict[tuple[Offer, str], str] = {}
        for ruling in tomllib.loads(text)["ruling"]:
            line = ruling["line"]
            for old, new in ruling.get("moved", {}).items():
                moved[old] = (new, line)
            for gone, successors in ruling.get("now", {}).items():
                offers = frozenset(Offer.from_text(successor) for successor in successors)
                replaced[Offer.from_text(gone)] = Change(line, offers)
            for changed, default in ruling.get("defaults", {}).items():
                defaults[Offer.from_text(changed), default] = line
            for added, default in ruling.get("new", {}).items():
                new_offers[Offer.from_text(added), default] = line
        return cls(moved, replaced, defaults, new_offers)

    def moved_offer(self, gone: Offer) -> Change | None:
        for old, (new, line) in self._moved.items():
            if gone.name == old or gone.name.startswith(f"{old}."):
                renamed = Offer(gone.kind, new + gone.name.removeprefix(old))
                return Change(line, frozenset({renamed}))
        return None

    def replacement_of(self, gone: Offer) -> Change | None:
        return self._replaced.get(gone)

    def line_of_default(self, declared: Declaration) -> str | None:
        return self._defaults.get((declared.offer, declared.default))


class Comparison:
    def __init__(
        self,
        before: Mapping[Offer, Declaration],
        after: Mapping[Offer, Declaration],
        changes: Changes,
    ) -> None:
        self._before = before
        self._after = after
        self._changes = changes
        self._named: defaultdict[str, list[str]] = defaultdict(list)
        self._refused: list[str] = []
        for offer in sorted(before):
            self._compare(before[offer])
        for (offer, default), line in changes.new.items():
            self._check_new(offer, default, line)

    def _compare(self, old: Declaration) -> None:
        if old.offer in self._after:
            self._compare_default(old, self._after[old.offer])
            return
        moved = self._changes.moved_offer(old.offer)
        renamed = old.offer if moved is None else next(iter(moved.successors))
        replacement = self._changes.replacement_of(renamed)
        change = replacement or moved
        gone = old.offer.to_text()
        if change is None:
            self._refused.append(f"LOST {gone}: no line names it")
        elif missing := change.successors - self._after.keys():
            self._refused.append(f"LOST {gone}: {_listed(missing)} is not there")
        elif replacement is not None:
            successors = [self._after[offer] for offer in sorted(replacement.successors)]
            told = f"{old.to_text()}: {_listed(successors) or 'gone'}"
            self._named[replacement.line].append(told)
        else:
            self._named[change.line].append(f"{gone}: {renamed.to_text()}")
            self._compare_default(old, self._after[renamed])

    def _compare_default(self, old: Declaration, new: Declaration) -> None:
        if old.default == new.default:
            return
        places = f"{old.default} at {old.place}, {new.default} at {new.place}"
        told = f"{new.offer.to_text()}: {places}"
        line = self._changes.line_of_default(new)
        if line is None:
            self._refused.append(f"CHANGED {told}")
        else:
            self._named[line].append(told)

    def _check_new(self, offer: Offer, default: str, line: str) -> None:
        declared = self._after.get(offer)
        found = "nothing" if declared is None else declared.to_text()
        if declared is not None and declared.default == default:
            self._named[line].append(f"{found}: new")
        else:
            self._refused.append(f"CHANGED {offer.to_text()}: ruled {default}, found {found}")

    @property
    def is_all_kept(self) -> bool:
        return bool(self._before) and not self._refused

    def report(self) -> Iterator[str]:
        for line, changed in self._named.items():
            yield f'"{line}"'
            yield from (f"    {change}" for change in changed)
        named = sum(len(changed) for changed in self._named.values())
        yield f"{len(self._before)} offers before, {named} changes named by a line above"
        yield from self._refused


def _listed(told: Iterable[Offer | Declaration]) -> str:
    return ", ".join(sorted(one.to_text() for one in told))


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
    return 0 if comparison.is_all_kept else 1


if __name__ == "__main__":
    sys.exit(main())
