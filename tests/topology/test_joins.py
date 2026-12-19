# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `Join` groups the events of a View by key and is ready at its count."""

from collections.abc import Mapping
from typing import Any

import msgspec
from msgspec import Struct

from substrate.event import Event
from substrate.topology.join import Join
from substrate.trigger import Ctx
from substrate.view.standard import KindBuffer, kind_buffer
from substrate.view.view import View, ViewName


class Verdict(Struct, frozen=True):
    round: int
    slot: int


VERDICTS = kind_buffer(Verdict)
VERDICT_PAYLOADS: View[tuple[dict[str, Any], ...]] = View(
    ViewName("verdict-payloads"), lambda: KindBuffer("Verdict"), lambda raw: tuple(raw)
)


def _by_round(verdict: Mapping[str, Any]) -> int:
    return int(verdict["round"])


def _context_after(view: View[Any], *verdicts: Verdict) -> Ctx[Verdict]:
    events = [
        Event(
            seq=seq,
            kind="Verdict",
            schema="Verdict@1",
            producer=None,
            t=0.0,
            payload=msgspec.to_builtins(verdict),
        )
        for seq, verdict in enumerate(verdicts)
    ]
    live = view.for_new_run()
    for event in events:
        live.update(event)
    return Ctx(events[-1], Verdict, {view.wire_name: live}, {})


def test_a_join_names_the_kind_it_counts() -> None:
    assert Join(on=Verdict, view=VERDICTS, count=1).kind == "Verdict"


def test_a_join_is_ready_when_the_group_reaches_its_count() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=3, key=_by_round)

    two_of_three = _context_after(VERDICTS, Verdict(1, 0), Verdict(1, 1))
    three_of_three = _context_after(VERDICTS, Verdict(1, 0), Verdict(1, 1), Verdict(1, 2))

    assert not join.ready(two_of_three)
    assert join.ready(three_of_three)


def test_events_of_another_group_do_not_make_a_join_ready() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=2, key=_by_round)

    context = _context_after(VERDICTS, Verdict(1, 0), Verdict(2, 0))

    assert join.group(context) == [Verdict(2, 0)]
    assert not join.ready(context)


def test_a_group_keeps_the_order_of_the_view() -> None:
    join = Join(on=Verdict, view=VERDICTS, count=2, key=_by_round)

    context = _context_after(
        VERDICTS, Verdict(1, 0), Verdict(2, 0), Verdict(1, 1), Verdict(2, 1), Verdict(1, 2)
    )

    assert join.group(context) == [Verdict(1, 0), Verdict(1, 1), Verdict(1, 2)]


def test_a_group_holds_what_its_view_decodes_to() -> None:
    join = Join(on=Verdict, view=VERDICT_PAYLOADS, count=1, key=_by_round)

    context = _context_after(VERDICT_PAYLOADS, Verdict(1, 0), Verdict(2, 0))

    assert join.group(context) == [{"round": 2, "slot": 0}]


def test_a_join_without_a_key_takes_the_whole_view() -> None:
    context = _context_after(VERDICTS, Verdict(1, 0), Verdict(2, 0), Verdict(3, 0))

    assert Join(on=Verdict, view=VERDICTS, count=3).group(context) == list(context[VERDICTS])
    assert Join(on=Verdict, view=VERDICTS, count=3).ready(context)
    assert not Join(on=Verdict, view=VERDICTS, count=4).ready(context)
