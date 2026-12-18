# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Holds four Trigger wiring mistakes for a test to check that `mypy --strict` rejects each."""

from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.view.standard import kind_buffer
from tests.support.typed_ensemble import Adjudicate, Candidate, Verdict


class Wrong(Struct, frozen=True):
    x: int


async def adj_body(inp: Adjudicate, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


adj = Producer(adj_body, (Verdict,))
candidates = kind_buffer(Candidate)

n1 = Trigger(on=Candidate, start=adj, input=lambda c: Wrong(1))

n2 = Trigger(
    on=Candidate,
    start=adj,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c.event.memberr == "x",
)

n3 = Trigger(
    on=Candidate,
    start=adj,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c[candidates] + 1 > 0,
)


async def other(inp: Wrong, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


p5 = Producer(other, (Verdict,))
n5 = Trigger(on=Candidate, start=p5, input=lambda c: Adjudicate(c[candidates]))
