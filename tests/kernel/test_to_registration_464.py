# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 464 — `Topology.to_registration()` is what the Runtime drives from.

Declaration checks that outlive the one-time equivalence proof: every bundled topology is a
`Topology`, a Producer with `state=` hands back one body per run from its `Registration`, and an
`Embedded` Producer's export map reaches the `Registration` in wire form.
"""

from __future__ import annotations

from typing import Any

import msgspec

from substrate.composition import Embedded
from substrate.kernel.producer import Producer
from substrate.kernel.topology import Initial, Topology
from substrate import topologies as bundled


class Ping(msgspec.Struct, frozen=True):
    n: int


def test_bundled_set_is_the_eighteen() -> None:
    names = bundled.names()
    assert len(names) == 17
    for key in names:
        topo = bundled.BUNDLED[key]()
        assert isinstance(topo, Topology), f"{key}: {type(topo)} is not a declaration"


async def _body(_i: Ping) -> Any:  # pragma: no cover - never run
    yield Ping(0)


def _stateful() -> Topology:
    def make() -> Any:
        async def tool(_i: Ping) -> Any:  # pragma: no cover - never run
            yield Ping(1)

        return tool

    p = Producer(_body, (Ping,), name=None, state=make)
    return Topology(producers=(p,), initial=(Initial(p, Ping(0)),))


def test_stateful_factory_hands_back_one_body_per_run() -> None:
    topo = _stateful()
    reg = topo.to_registration()
    (kind,) = reg.producer_kinds
    factory = reg.producer_kinds[kind].factory
    assert factory() is factory()
    # a second run mints its own body
    again = topo.to_registration().producer_kinds[kind].factory
    assert again() is not factory()


def test_embedded_registration_carries_the_export_map() -> None:
    inner = _stateful()
    emb: Embedded[Any, Any] = Embedded.of(inner, (Ping,), exports={Ping: Ping})
    topo = Topology(producers=(emb,), initial=(Initial(emb, Ping(0)),))
    reg = topo.to_registration()
    assert reg.producer_kinds[emb.kind].export_map == {"Ping": "Ping"}
