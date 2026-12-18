# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `Topology.to_registration()` carries per-run Producer bodies and an export map."""

from __future__ import annotations

from typing import Any

import msgspec

from substrate.producer.embedded import Embedded
from substrate.producer.definition import Producer
from substrate.topology.definition import Initial, Topology


class Ping(msgspec.Struct, frozen=True):
    n: int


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
    again = topo.to_registration().producer_kinds[kind].factory
    assert again() is not factory()


def test_embedded_registration_carries_the_export_map() -> None:
    inner = _stateful()
    emb: Embedded[Any, Any] = Embedded.of(inner, (Ping,), exports={Ping: Ping})
    topo = Topology(producers=(emb,), initial=(Initial(emb, Ping(0)),))
    reg = topo.to_registration()
    assert reg.producer_kinds[emb.kind].export_map == {"Ping": "Ping"}
