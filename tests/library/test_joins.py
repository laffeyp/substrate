# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 449 — `Join`, the named fan-in (stage 9, card 1).

Unit: `Join.ready` is false at count-1 and true at count, grouped by `key`, on both trigger APIs
(the raw `TriggerContext` and the typed `Ctx`); with no `key` the whole View is one group.
"""

from types import SimpleNamespace
from typing import Any

from msgspec import Struct

from substrate.joins import Join
from substrate.kernel.names import ViewName
from substrate.kernel.trigger import Ctx
from substrate.kernel.view import View
from substrate.views import KindBuffer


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
    """A stand-in `TriggerContext`: the `verdicts` View's value and the current event's payload."""
    return SimpleNamespace(
        views={"verdicts": SimpleNamespace(value=lambda: items)},
        event=SimpleNamespace(payload=current),
        staged={},
    )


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
    assert not j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
    items.append(_verdict(1, 2))
    assert j.ready_in(Ctx(_raw(items, items[-1]), Verdict))


def test_groups_by_key_and_keeps_view_order() -> None:
    j = _join(2)
    items = [_verdict(1, 0), _verdict(2, 0), _verdict(1, 1), _verdict(2, 1), _verdict(1, 2)]
    # the current event is round 2's first verdict: round 1's three do not count toward it
    current = items[1]
    assert j.group(_raw(items[:2], current)) == [items[1]]
    assert not j.ready(_raw(items[:2], current))
    # round 1 has 3 (>= 2); its group is the round's verdicts in arrival order
    assert j.group(_raw(items, items[4])) == [items[0], items[2], items[4]]
    assert j.group_in(Ctx(_raw(items, items[4]), Verdict)) == [items[0], items[2], items[4]]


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
    assert j.group_in(Ctx(context, dict)) == items
