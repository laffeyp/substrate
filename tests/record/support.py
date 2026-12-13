# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
import asyncio
from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path
from typing import Any

from msgspec import Struct

from substrate.kernel.names import ViewName
from substrate.kernel.producer import Producer
from substrate.kernel.route import Route, Slot
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.trigger import Once, PerEvent, Trigger
from substrate.kernel.view import View
from substrate.predicates import completed
from substrate.termination import all_completed, any_of, cancel_all_others
from substrate.views import KindBuffer, kind_buffer

RECORDS_DIRECTORY = Path(__file__).resolve().parent.parent / "fixtures" / "records"
SCOUTS_BEFORE_RULING = 3
ROUND_ROBIN_LINES = 6
FAST_SCOUTS = ("alpha", "beta", "gamma")
SLOW_SCOUTS = ("delta", "epsilon")


class Finding(Struct, frozen=True):
    member: str
    severity: int


class Ruling(Struct, frozen=True):
    severity: int


class Opening(Struct, frozen=True):
    pass


class Line(Struct, frozen=True):
    speaker: str
    text: str


class Turn(Struct, frozen=True):
    previous: str


class Chunk(Struct, frozen=True):
    text: str


class Pulse(Struct, frozen=True):
    n: int


class Echoed(Struct, frozen=True):
    n: int


class Oversized(Struct, frozen=True):
    big: int


class Judged(Struct, frozen=True):
    scouts: int


class TriggerName(StrEnum):
    ECHO_STAGED = "echo-staged"
    ECHO_UNSEALABLE = "echo-unsealable"
    ECHO_QUARANTINED = "echo-quarantined"


def _scout(name: str, severity: int, slow: bool) -> Producer[None, Finding]:
    async def scout(_: None, /) -> AsyncIterator[Finding]:
        if slow:
            await asyncio.sleep(3600)
        yield Finding(member=name, severity=severity)

    return Producer(scout, (Finding,), key=name, deterministic=True)


def fan_out_and_cancel() -> Topology:
    """Three fast scouts and two slow ones start together; once three findings are in, a judge
    rules and cancels the two still sleeping."""
    fast = tuple(_scout(name, index + 1, False) for index, name in enumerate(FAST_SCOUTS))
    slow = tuple(_scout(name, 5, True) for name in SLOW_SCOUTS)

    async def judge(inp: Judged, /) -> AsyncIterator[Ruling]:
        yield Ruling(severity=inp.scouts)

    judge_producer = Producer(judge, (Ruling,), deterministic=True)
    findings = kind_buffer(Finding)
    return Topology(
        producers=(*fast, *slow, judge_producer),
        views=(findings,),
        triggers=(
            Trigger(
                on=Finding,
                start=judge_producer,
                when=lambda c: len(c[findings]) >= SCOUTS_BEFORE_RULING,
                input=lambda c: Judged(scouts=len(c[findings])),
                policy=Once(),
            ),
        ),
        initial=tuple(Initial(producer, None) for producer in (*fast, *slow)),
        termination=any_of(cancel_all_others(completed(judge_producer)), all_completed()),
    )


def round_robin() -> Topology:
    """Two speakers answer each other until six lines are in the transcript. The first speaker
    is both the initial producer and the target of the wrap-around trigger; a route stages the
    latest line for the next turn."""

    def make_speaker(key: str) -> Producer[Turn, Line]:
        async def speaker(inp: Turn, /) -> AsyncIterator[Line]:
            yield Line(speaker=key, text=f"{key} answers {inp.previous}")

        return Producer(speaker, (Line,), key=key, deterministic=True)

    first, second = make_speaker("1"), make_speaker("2")
    transcript: View[tuple[Any, ...]] = View(
        ViewName("transcript"), lambda: KindBuffer("Line"), lambda raw: tuple(raw)
    )
    latest: Slot[str] = Slot(str, name="latest")
    return Topology(
        producers=(first, second),
        views=(transcript,),
        routes=(Route(on=Line, into=latest, transform=lambda event: event.text, name="remember"),),
        triggers=(
            Trigger(
                on=Line,
                start=second,
                when=lambda c: c.event.speaker == "1" and len(c[transcript]) < ROUND_ROBIN_LINES,
                input=lambda c: Turn(previous=c[latest] or ""),
                policy=PerEvent(),
            ),
            Trigger(
                on=Line,
                start=first,
                when=lambda c: c.event.speaker == "2" and len(c[transcript]) < ROUND_ROBIN_LINES,
                input=lambda c: Turn(previous=c[latest] or ""),
                policy=PerEvent(),
            ),
        ),
        initial=(Initial(first, Turn(previous="the opening")),),
        termination=quiescence(),
    )


def multiline_payload() -> Topology:
    """One producer whose payload text holds real newlines."""

    async def writer(_: None, /) -> AsyncIterator[Chunk]:
        yield Chunk(text="first line\nsecond line\nthird line")

    producer = Producer(writer, (Chunk,), deterministic=True)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, None),),
        termination=quiescence(),
    )


def every_lifecycle_kind() -> Topology:
    """A run that writes all twelve lifecycle kinds: a failing producer, a producer cancelled
    when the source completes, a payload the encoding refuses, a route injection, an input that
    cannot be sealed and a predicate that raises."""

    async def source(_: None, /) -> AsyncIterator[Pulse]:
        for n in (1, 2, 3):
            yield Pulse(n=n)

    async def echo(inp: dict[str, Any], /) -> AsyncIterator[Echoed]:
        yield Echoed(n=inp["n"])

    async def failing(_: None, /) -> AsyncIterator[Echoed]:
        raise RuntimeError("the failing producer fails")
        yield Echoed(n=0)

    async def lingering(_: None, /) -> AsyncIterator[Echoed]:
        await asyncio.sleep(3600)
        yield Echoed(n=0)

    async def oversized(_: None, /) -> AsyncIterator[Oversized]:
        yield Oversized(big=2**60)

    def raising_predicate(_: object) -> bool:
        raise RuntimeError("the predicate raises")

    source_producer = Producer(source, (Pulse,), deterministic=True)
    echo_producer = Producer(echo, (Echoed,), deterministic=True)
    failing_producer = Producer(failing, (Echoed,), deterministic=True)
    lingering_producer = Producer(lingering, (Echoed,), deterministic=True)
    oversized_producer = Producer(oversized, (Oversized,), deterministic=True)
    last_pulse: Slot[int] = Slot(int, name="last-pulse")
    return Topology(
        producers=(
            source_producer,
            echo_producer,
            failing_producer,
            lingering_producer,
            oversized_producer,
        ),
        routes=(Route(on=Pulse, into=last_pulse, transform=lambda e: e.n, name="stage-pulse"),),
        triggers=(
            Trigger(
                on=Pulse,
                start=echo_producer,
                input=lambda c: {"n": c[last_pulse]},
                policy=PerEvent(),
                name=TriggerName.ECHO_STAGED,
            ),
            Trigger(
                on=Pulse,
                start=echo_producer,
                input=lambda c: object(),
                policy=PerEvent(),
                name=TriggerName.ECHO_UNSEALABLE,
            ),
            Trigger(
                on=Pulse,
                start=echo_producer,
                when=raising_predicate,
                input=lambda c: {"n": 0},
                policy=PerEvent(),
                name=TriggerName.ECHO_QUARANTINED,
            ),
        ),
        initial=tuple(
            Initial(producer, None)
            for producer in (
                source_producer,
                failing_producer,
                lingering_producer,
                oversized_producer,
            )
        ),
        termination=any_of(cancel_all_others(completed(source_producer)), all_completed()),
    )


TOPOLOGIES: dict[str, Callable[[], Topology]] = {
    "fan_out_and_cancel": fan_out_and_cancel,
    "round_robin": round_robin,
    "multiline_payload": multiline_payload,
    "every_lifecycle_kind": every_lifecycle_kind,
}


def committed_record(name: str) -> Path:
    return RECORDS_DIRECTORY / f"{name}.record"
