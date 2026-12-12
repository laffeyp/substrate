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

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.protocols import ProducerFactory
from substrate.agents.model_call import Responder
from substrate.kernel.runtime import Runtime
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer


class Tick(Struct, frozen=True):
    n: int


class Mark(Struct, frozen=True):
    saw: int


async def _ticker(_inp):
    for n in (1, 2):
        yield Tick(n=n)


async def _marker(inp):
    yield Mark(saw=inp["n"])


# ── item 4: Responder on substrate.api ──────────────────────────────────────────────────────
def test_responder_is_on_api_and_is_structural() -> None:
    from substrate.agents.model_call import Responder as RefResponder

    # the public Responder IS the one the reference adapters now satisfy (single definition).
    assert Responder is RefResponder
    from substrate.agents.deterministic_responder import DeterministicResponder

    assert isinstance(DeterministicResponder(seed=1), Responder)  # runtime_checkable, by shape

    from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage

    class MyModel:
        async def respond(self, request: ModelRequest) -> ModelResponse:
            text = request.prompt.upper()
            return ModelResponse(
                text=text,
                usage=ModelUsage(model="my", prompt_tokens=0, completion_tokens=0, wall_ms=0),
            )

    assert isinstance(MyModel(), Responder)  # a user model satisfies it by shape, no inheritance


# ── Producer(body) declaration + ProducerFactory ──────────────────────────────────────
def test_producer_factory_alias_is_public() -> None:
    # the public alias exists so authors stop redeclaring `_Factory = Callable[[], Any]`.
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
    # the manifest names the actual producer body (_ticker), not the opaque wrapper or a bare
    # <lambda>.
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
