# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Lists what a repository offered at one commit and does not offer, or offers changed, at another.

Usage:
    uv run python scripts/compare_offers.py BEFORE AFTER CHANGES
        [--repository FOLDER] [--tool-events FOLDER COMMIT]

BEFORE and AFTER are commits of the repository in FOLDER, which is the current one if left out. An
offer of either repository is a command or one of its options, a tool of a session, and a Struct of
a tool's arguments or one of its fields. Those of substrate are also a public name, an example
topology or one of its parameters, and the Structs of an example. Those of substrate-ui are also a
route of its server, an application or one of its inputs, and the events of the session with their
fields and values. They are read from the text of the files, so nothing of either commit is run. An
option, a parameter, an input and a field have a default, which is compared as it is written.

The session of substrate-ui took the events of its tools from substrate before they were its own.
With `--tool-events` they are read from a COMMIT of substrate in FOLDER, beside what BEFORE offered.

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
import sys
import tomllib
from collections import defaultdict
from collections.abc import Iterable, Iterator, Mapping, Sequence
from pathlib import Path
from typing import NamedTuple

from offers import NO_DEFAULT, Declaration, Kind, Offer, offers_of, sources_at, tool_loop_events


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
        if old.default == NO_DEFAULT and old.offer.kind is Kind.FIELD:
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
        offers_of(sources_at(given.repository, given.after)),
        Changes.from_toml(given.changes.read_text(encoding="utf-8")),
    )
    for line in comparison.report():
        print(line)
    return 0 if comparison.is_all_kept else 1


if __name__ == "__main__":
    sys.exit(main())
