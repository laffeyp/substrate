# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""

from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate.producer.producer import Producer
from substrate.trigger import Trigger
from substrate.view.standard import kind_buffer
from tests.support.typed_ensemble import Adjudicate, Candidate, Verdict


class Wrong(Struct, frozen=True):
    x: int


async def adjudicate(given: Adjudicate, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


async def take_the_wrong_input(given: Wrong, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


judge = Producer(adjudicate, (Verdict,))
misled_judge = Producer(take_the_wrong_input, (Verdict,))
candidates = kind_buffer(Candidate)

input_of_another_type = Trigger(on=Candidate, start=judge, input=lambda c: Wrong(1))

misspelled_field = Trigger(
    on=Candidate,
    start=judge,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c.event.memberr == "x",
)

sum_of_a_view_and_a_number = Trigger(
    on=Candidate,
    start=judge,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c[candidates] + 1 > 0,
)

producer_that_takes_another_input = Trigger(
    on=Candidate, start=misled_judge, input=lambda c: Adjudicate(c[candidates])
)
