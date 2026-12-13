# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 457 (stage 10, A1): `Record`, the read model over the log.

Additive: nothing but this test reads `Record` yet. The checks run against the committed
fan-out-and-cancel record (typed events, the firing index, `explain` parity with
`explain_producer`), the committed record that holds all twelve lifecycle kinds, and a built
record that carries a blob Claim Check (resolved by default, raw through `events_raw`).
"""

import msgspec
import pytest
from msgspec import Struct

import substrate.kernel.log.read_model as read_model
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import PerEvent
from substrate.record_views.provenance import explain_producer
from substrate.termination import any_of
from substrate.kernel.termination import quiescence
from substrate.views import PerKindLatest
from substrate.kernel.constants import BLOB_THRESHOLD_BYTES
from substrate.kernel.kinds import LIFECYCLE_KINDS
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.trigger import Trigger
from substrate.kernel.view import View
from substrate.kernel.names import ViewName
from substrate.kernel.errors import ProducerNotFound
from substrate.kernel.lifecycle import (
    LIFECYCLE_STRUCT_BY_KIND,
    ProducerCompleted,
    ProducerStarted,
    RunStarted,
    TriggerFired,
)
from substrate.kernel.log.read_model import Record
from substrate.kernel.envelope import Event
from tests.record.support import TOPOLOGIES, committed_record

CI_RECORD = committed_record("fan_out_and_cancel")


def test_events_are_typed_in_seq_order_and_match_the_dicts():
    dicts = list(read_record(CI_RECORD))
    events = list(Record.open(CI_RECORD).events())
    assert [e.seq for e in events] == [d["seq"] for d in dicts] == list(range(len(dicts)))
    assert all(isinstance(e, Event) for e in events)
    typed = 0
    for event, env in zip(events, dicts, strict=True):
        assert (event.kind, event.schema, event.t) == (env["kind"], env["schema"], env["t"])
        if event.kind in LIFECYCLE_STRUCT_BY_KIND:
            assert type(event.payload) is LIFECYCLE_STRUCT_BY_KIND[event.kind]
            assert msgspec.to_builtins(event.payload) == env["payload"]
            typed += 1
        else:
            assert event.payload == env["payload"]
    assert isinstance(events[0].payload, RunStarted)
    assert {type(e.payload) for e in events} >= {TriggerFired, ProducerStarted, ProducerCompleted}
    assert typed > 0


def test_every_lifecycle_kind_has_a_struct():
    # The projections read RunStarted, TriggerFired, ProducerStarted, RunFinalised and (narrate) the
    # rest of the twelve; events() covers all twelve, so none is left as a bare dict. The committed
    # record that writes all twelve kinds decodes each one to its Struct.
    assert set(LIFECYCLE_STRUCT_BY_KIND) == set(LIFECYCLE_KINDS)
    events = list(Record.open(committed_record("every_lifecycle_kind")).events())
    assert {e.kind for e in events if e.kind in LIFECYCLE_STRUCT_BY_KIND} == set(LIFECYCLE_KINDS)
    for event in events:
        if event.kind in LIFECYCLE_STRUCT_BY_KIND:
            assert type(event.payload) is LIFECYCLE_STRUCT_BY_KIND[event.kind], event.kind


def test_explain_matches_explain_producer_for_every_instance():
    record = Record.open(CI_RECORD)
    instances = [e.payload.instance for e in record.events() if isinstance(e.payload, TriggerFired)]
    assert len(instances) >= 3
    for instance in instances:
        assert record.explain(instance) == explain_producer(CI_RECORD, instance)
    kind = record.explain(instances[0]).kind
    assert record.explain(f"{kind}[{instances[0]}]") == explain_producer(CI_RECORD, instances[0])
    with pytest.raises(ProducerNotFound):
        record.explain("no-such-instance")


def test_opening_once_reads_the_file_once(monkeypatch):
    calls = []
    real = read_model._read_record_raw

    def counting(root, **kw):
        calls.append(root)
        return real(root, **kw)

    monkeypatch.setattr(read_model, "_read_record_raw", counting)
    record = Record.open(CI_RECORD)
    instance = next(
        e.payload.instance for e in record.events() if isinstance(e.payload, TriggerFired)
    )
    record.explain(instance)
    record.explain(instance)
    list(record.events())
    list(record.events_raw())
    assert len(calls) == 1


# ── blob Claim Check ─────────────────────────────────────────────────────────────────────────
BLOB_LEN = BLOB_THRESHOLD_BYTES + 1


class Big(Struct, frozen=True):
    blob: str


class Saw(Struct, frozen=True):
    n: int


async def _emit_big(_input):
    yield Big(blob="x" * BLOB_LEN)


async def _saw(inp):
    yield Saw(n=inp["n"])


_emit = Producer(_emit_big, (Big,))
_saw_producer = Producer(_saw, (Saw,))
_big_view = View(ViewName("big"), lambda: PerKindLatest("Big"), lambda raw: raw)

_topo = Topology(
    producers=(_emit, _saw_producer),
    views=(_big_view,),
    initial=(Initial(_emit, input=None),),
    triggers=(
        Trigger(
            on=Big,
            when=lambda c: len(c[_big_view]["blob"]) == BLOB_LEN,
            start=_saw_producer,
            input=lambda c: {"n": BLOB_LEN},
            policy=PerEvent(),
        ),
    ),
    termination=any_of(quiescence()),
)


async def test_blob_stub_resolves_by_default_and_is_raw_through_the_raw_path(tmp_path):
    root = tmp_path / "run"
    await Runtime(root, persistent=True).run(_topo)
    record = Record.open(root)

    raw = next(e for e in record.events_raw() if e["kind"] == "Big")
    assert set(raw["payload"]) == {"$blob", "bytes"}
    # read_record keeps its flag and default: the stub, unless asked.
    assert set(next(e for e in read_record(root) if e["kind"] == "Big")["payload"]) == {
        "$blob",
        "bytes",
    }

    resolved = next(e for e in record.events() if e.kind == "Big")
    assert resolved.payload == {"blob": "x" * BLOB_LEN}
    stub = next(e for e in record.events(resolve_blobs=False) if e.kind == "Big")
    assert set(stub.payload) == {"$blob", "bytes"}
    # the cache was not rewritten by resolving
    assert set(next(e for e in record.events_raw() if e["kind"] == "Big")["payload"]) == {
        "$blob",
        "bytes",
    }
    # the firing index survives an offloaded application frame (the index reads lifecycle only)
    saw_instance = next(
        e.payload.instance
        for e in record.events()
        if isinstance(e.payload, TriggerFired) and e.payload.factory == "saw"
    )
    assert record.explain(saw_instance) == explain_producer(root, saw_instance)


def test_every_committed_record_decodes_to_typed_events():
    assert len(TOPOLOGIES) == 4
    seen: set[str] = set()
    for name in TOPOLOGIES:
        for event in Record.open(committed_record(name)).events():
            if event.kind in LIFECYCLE_STRUCT_BY_KIND:
                assert type(event.payload) is LIFECYCLE_STRUCT_BY_KIND[event.kind], name
                seen.add(event.kind)
    assert {"substrate.RunStarted", "substrate.TriggerFired", "substrate.RunFinalised"} <= seen
