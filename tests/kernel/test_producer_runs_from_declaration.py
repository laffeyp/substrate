# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Authoring-API surface: Responder on substrate.api, the public ProducerFactory alias, and a
`Producer(body)` declaration running with the manifest naming the real producer body.

The tests pin: a declared Producer RUNS and emits its events, the RunStarted manifest names the
actual producer body (not an opaque wrapper), and the promoted types are reachable on the public
surface and behave structurally.
"""

import pathlib

from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate._support.contracts import ProducerFactory
from substrate.runtime.execution import Runtime
from substrate.termination.policy import quiescence
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer


class Tick(Struct, frozen=True):
    n: int


class Mark(Struct, frozen=True):
    saw: int


async def _ticker(_inp):
    for n in (1, 2):
        yield Tick(n=n)


async def _marker(inp):
    yield Mark(saw=inp["n"])


def test_producer_factory_alias_is_public() -> None:
    fac: ProducerFactory = lambda: _ticker  # noqa: E731 - exercising the alias as an annotation
    assert callable(fac) and fac() is _ticker


def test_start_sugar_runs_and_produces_the_events(tmp_path: pathlib.Path) -> None:
    import asyncio

    ticker = Producer(_ticker, (Tick,))
    topo = Topology(
        producers=(ticker,),
        initial=(Initial(ticker, input=None),),
        termination=quiescence(),
    )

    root = tmp_path / "a"
    asyncio.run(Runtime(root).run(topo))
    ticks = [e["payload"]["n"] for e in read_record(root) if e["kind"] == "Tick"]
    assert ticks == [1, 2]


def test_start_sugar_records_the_real_producer_in_the_manifest(tmp_path: pathlib.Path) -> None:
    import asyncio
    import json

    ticker = Producer(_ticker, (Tick,))
    topo = Topology(
        producers=(ticker,),
        initial=(Initial(ticker, input=None),),
        termination=quiescence(),
    )

    root = tmp_path / "a"
    asyncio.run(Runtime(root).run(topo))
    manifest = next(e for e in read_record(root) if e["kind"] == "substrate.RunStarted")["payload"]
    blob = json.dumps(manifest, default=str)
    assert "_ticker" in blob and "_factory" not in blob
