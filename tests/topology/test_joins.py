# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `Join` groups the events of a View by key and is ready at its count."""

from types import SimpleNamespace
from typing import Any

from msgspec import Struct

from substrate.event import Event
from substrate.topology.join import Join
from substrate.trigger import Ctx
from substrate.view.definition import View, ViewName
from substrate.view.standard import KindBuffer


class Verdict(Struct, frozen=True):
    round: int
    slot: int
    passed: bool
    returncode: int
    summary: str
    source: str


VERDICTS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("verdicts"), lambda: KindBuffer("Verdict"), lambda raw: tuple(raw)
)

ITEMS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("items"), lambda: KindBuffer("dict"), lambda raw: tuple(raw)
)


def _verdict(rnd: int, slot: int) -> dict[str, Any]:
    return {
        "round": rnd,
        "slot": slot,
        "passed": False,
        "returncode": 1,
        "summary": "fail",
        "source": "gate",
    }


def _raw(items: list[dict[str, Any]], current: dict[str, Any]) -> Any:
    return SimpleNamespace(
        views={"verdicts": SimpleNamespace(value=lambda: items)},
        event=SimpleNamespace(payload=current),
        staged={},
    )


def _context(view: str, items: list[dict[str, Any]], on: type) -> Ctx[Any]:
    event = Event(
        seq=0,
        kind=on.__name__,
        schema=f"{on.__name__}@1",
        producer=None,
        t=0.0,
        payload=items[-1],
    )
    return Ctx(event, on, {view: SimpleNamespace(value=lambda: items)}, {})


def _join(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)


def test_join_names_the_kind_it_counts() -> None:
    assert _join(3).kind == "Verdict"


def test_ready_is_false_at_count_minus_one_and_true_at_count_raw_api() -> None:
    j = _join(3)
    items = [_verdict(1, 0), _verdict(1, 1)]
    assert not j.ready(_raw(items, items[-1]))
    items.append(_verdict(1, 2))
    assert j.ready(_raw(items, items[-1]))


def test_ready_is_false_at_count_minus_one_and_true_at_count_typed_api() -> None:
    j = _join(3)
    items = [_verdict(1, 0), _verdict(1, 1)]
    assert not j.ready_in(_context("verdicts", items, Verdict))
    items.append(_verdict(1, 2))
    assert j.ready_in(_context("verdicts", items, Verdict))


def test_groups_by_key_and_keeps_view_order() -> None:
    j = _join(2)
    items = [_verdict(1, 0), _verdict(2, 0), _verdict(1, 1), _verdict(2, 1), _verdict(1, 2)]
    current = items[1]
    assert j.group(_raw(items[:2], current)) == [items[1]]
    assert not j.ready(_raw(items[:2], current))
    assert j.group(_raw(items, items[4])) == [items[0], items[2], items[4]]
    assert j.group_in(_context("verdicts", items, Verdict)) == [items[0], items[2], items[4]]


def test_whole_view_join_is_one_group_in_view_order() -> None:
    items = [{"i": 0}, {"i": 1}, {"i": 2}]
    context = SimpleNamespace(
        views={"items": SimpleNamespace(value=lambda: items)},
        event=SimpleNamespace(payload=items[-1]),
        staged={},
    )
    j = Join(on=dict, view=ITEMS, count=3)
    assert j.group(context) == items
    assert j.ready(context)
    assert not Join(on=dict, view=ITEMS, count=4).ready(context)
    assert j.group_in(_context("items", items, dict)) == items
