# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Small topologies the robustness tests run: bad values, blobs, cooldowns and failing parts."""

from enum import StrEnum

from msgspec import Struct

from substrate.event import Subscription
from substrate.producer.definition import Producer
from substrate.runtime.payload_resolution import BLOB_THRESHOLD_BYTES
from substrate.termination.policy import Decision, TerminationPolicy
from substrate.topology.definition import Initial, Topology
from substrate.trigger import Logical, PerEvent, PerKey, Trigger
from substrate.view.definition import View, ViewName
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import quiescence


class Kind(StrEnum):
    A = "a"
    C = "c"


class TrigId(StrEnum):
    T = "t"


class Ok(Struct, frozen=True):
    n: int


class BadInt(Struct, frozen=True):
    big: int


async def emits_bad_int(_input):
    yield BadInt(big=2**60)


_emits_bad_int = Producer(emits_bad_int, (BadInt,))
bad_int_topo = Topology(
    producers=(_emits_bad_int,),
    initial=(Initial(_emits_bad_int, None),),
    termination=quiescence(),
)


async def producer_ok(_input):
    yield Ok(n=1)


_producer_a = Producer(producer_ok, (Ok,), name=Kind.A)
_producer_c = Producer(producer_ok, (Ok,), name=Kind.C)
bad_resolved_input_topo = Topology(
    producers=(_producer_a, _producer_c),
    initial=(Initial(_producer_a, None),),
    triggers=(
        Trigger(
            on=Ok,
            start=_producer_c,
            input=lambda c: {"big": 2**60},
            policy=PerEvent(),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


_producer_ok = Producer(producer_ok, (Ok,))
bad_initial_input_topo = Topology(
    producers=(_producer_ok,),
    initial=(Initial(_producer_ok, {"big": 2**60}),),
    termination=quiescence(),
)


bad_perkey_topo = Topology(
    producers=(_producer_a, _producer_c),
    initial=(Initial(_producer_a, None),),
    triggers=(
        Trigger(
            on=Ok,
            start=_producer_c,
            input=lambda c: None,
            policy=PerKey(lambda event: 2**60),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


class Big(Struct, frozen=True):
    blob: str


async def emits_big(_input):
    yield Big(blob="x" * (BLOB_THRESHOLD_BYTES + 1))


_emits_big = Producer(emits_big, (Big,))
big_topo = Topology(
    producers=(_emits_big,),
    initial=(Initial(_emits_big, None),),
    termination=quiescence(),
)


async def count_three(_input):
    for n in range(3):
        yield Ok(n=n)


count_three_producer = Producer(count_three, (Ok,))
count_to_three_ok = Topology(
    producers=(count_three_producer,),
    initial=(Initial(count_three_producer, None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


cooldown_topo = Topology(
    producers=(count_three_producer, _producer_c),
    initial=(Initial(count_three_producer, None),),
    triggers=(
        Trigger(
            on=Ok,
            start=_producer_c,
            input=lambda c: None,
            policy=PerEvent(),
            cooldown=Logical(100),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


class Spawned(Struct, frozen=True):
    tag: int


async def emit_four(_input):
    for n in range(4):
        yield Ok(n=n)


async def spawned_producer(_input):
    yield Spawned(tag=1)


_emit_four = Producer(emit_four, (Ok,))
_spawned = Producer(spawned_producer, (Spawned,))
cooldown_two_topo = Topology(
    producers=(_emit_four, _spawned),
    initial=(Initial(_emit_four, None),),
    triggers=(
        Trigger(
            on=Ok,
            start=_spawned,
            input=lambda c: None,
            policy=PerEvent(),
            cooldown=Logical(2),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


async def emit_keys(inp):
    for n in inp["keys"]:
        yield Ok(n=n)


_emit_keys = Producer(emit_keys, (Ok,))
perkey_cooldown_topo = Topology(
    producers=(_emit_keys, _spawned),
    initial=(Initial(_emit_keys, {"keys": [1, 2, 9, 9, 9, 2]}),),
    triggers=(
        Trigger(
            on=Ok,
            start=_spawned,
            input=lambda c: None,
            policy=PerKey(lambda event: event.payload["n"]),
            cooldown=Logical(2),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


big_resolved_topo = Topology(
    producers=(_producer_ok, _spawned),
    initial=(Initial(_producer_ok, None),),
    triggers=(
        Trigger(
            on=Ok,
            start=_spawned,
            input=lambda c: {"big": "y" * (BLOB_THRESHOLD_BYTES + 1)},
            policy=PerEvent(),
            name=TrigId.T,
        ),
    ),
    termination=quiescence(),
)


class BoomView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"Ok"}))

    def update(self, event):
        raise RuntimeError("view exploded")

    def value(self):
        return None


view_failure_topo = Topology(
    producers=(count_three_producer,),
    views=(View(ViewName("boom"), BoomView, lambda raw: raw),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)


class BoomOnControlView:
    deterministic = True

    def __init__(self):
        self.subscription = Subscription(kinds=frozenset({"substrate.TriggerFired"}))

    def update(self, event):
        raise RuntimeError("boom on control")

    def value(self):
        return None


view_failure_midcascade_topo = Topology(
    producers=(count_three_producer,),
    views=(View(ViewName("boom"), BoomOnControlView, lambda raw: raw),),
    initial=(Initial(count_three_producer, None),),
    termination=quiescence(),
)


def _final_payload_policy():
    return TerminationPolicy(
        "finalise_with_payload",
        lambda c: (
            Decision.FINALISE_RUN
            if c.counts("substrate.ProducerCompleted") >= 1
            else Decision.CONTINUE
        ),
        finalisation=lambda c: {"summary": "done", "ticks": c.counts("Ok")},
    )


final_payload_topo = Topology(
    producers=(count_three_producer,),
    initial=(Initial(count_three_producer, None),),
    termination=_final_payload_policy(),
)


no_payload_topo = count_to_three_ok


bad_final_payload_topo = Topology(
    producers=(count_three_producer,),
    initial=(Initial(count_three_producer, None),),
    termination=TerminationPolicy(
        "finalise_bad_payload",
        lambda c: (
            Decision.FINALISE_RUN
            if c.counts("substrate.ProducerCompleted") >= 1
            else Decision.CONTINUE
        ),
        finalisation=lambda c: {"big": 2**60},
    ),
)


class _RaisingPolicy(TerminationPolicy):
    def __init__(self):
        super().__init__("raising", lambda c: Decision.CONTINUE)

    def decide(self, context):
        raise RuntimeError("policy exploded")


kernel_error_topo = Topology(
    producers=(count_three_producer,),
    initial=(Initial(count_three_producer, None),),
    termination=_RaisingPolicy(),
)
