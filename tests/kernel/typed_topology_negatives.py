# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Four wiring mistakes the typed declaration turns into mypy --strict errors (sprint 365,
the observation contract's second leg). This module is NOT collected by pytest (its name
does not start with test_) and NOT part of the mypy gate (the gate checks src/substrate only); it
holds deliberate type errors, run through mypy by tests/kernel/test_typed_topology.py, which asserts
each mistake is flagged on its line. Adapted from the prototype's negative.py.

The four are, from the design review r3 "Test rewrite of the ensemble topology": an input
mapping returning the wrong type for the started Producer; a predicate reading a misspelled
event field; a View value used as the wrong type; a Trigger starting a Producer with a
different input type.
"""

from __future__ import annotations

from collections.abc import AsyncIterator

from msgspec import Struct

from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.views import kind_buffer
from tests.support.typed_ensemble import Adjudicate, Candidate, Verdict


class Wrong(Struct, frozen=True):
    x: int


async def adj_body(inp: Adjudicate, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


adj = Producer(adj_body, (Verdict,))
candidates = kind_buffer(Candidate)

# N1 — ERROR: the input mapping returns Wrong, but `start=adj` accepts Adjudicate.
n1 = Trigger(on=Candidate, start=adj, input=lambda c: Wrong(1))

# N2 — ERROR: the predicate reads `c.event.memberr`; Candidate has `member`, not `memberr`.
n2 = Trigger(
    on=Candidate,
    start=adj,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c.event.memberr == "x",
)

# N3 — ERROR: the View value is a tuple[Candidate, ...]; adding 1 to it is a type error.
n3 = Trigger(
    on=Candidate,
    start=adj,
    input=lambda c: Adjudicate(c[candidates]),
    when=lambda c: c[candidates] + 1 > 0,
)


# N5 — ERROR: the Trigger starts a Producer whose input type (Wrong) differs from the input
# mapping's return type (Adjudicate).
async def other(inp: Wrong, /) -> AsyncIterator[Verdict]:
    yield Verdict("a", "b")


p5 = Producer(other, (Verdict,))
n5 = Trigger(on=Candidate, start=p5, input=lambda c: Adjudicate(c[candidates]))
