# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests provenance, `view_at`, `decisions_between` and first divergence over run records."""

import time
import uuid
from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.record.projections.provenance import explain_producer, trace_ancestry, view_at
from substrate.record.projections.divergence import first_divergence
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import Decision, TerminationPolicy, quiescence
from substrate.view.standard import KindCount, kind_count, producer_buffer
from substrate.topology.definition import Initial, Topology
from substrate.producer.producer import Producer
from substrate.trigger import Trigger
from substrate.exceptions import ProducerNotFoundError, SequenceOutOfRangeError
from substrate.record.projections.provenance import decisions_between


class CountReached(Struct, frozen=True):
    n: int


class Doubled(Struct, frozen=True):
    original: int
    doubled: int


async def counter(_input):
    for n in range(1, 4):
        yield CountReached(n=n)


async def doubler(inp):
    yield Doubled(original=inp["n"], doubled=inp["n"] * 2)


class _Name(StrEnum):
    COUNTER = "counter"
    NOOP = "noop"
    DOUBLE_EACH = "double-each"


_counter = Producer(counter, (CountReached,))
_doubler = Producer(doubler, (Doubled,))

_doubler_topo = Topology(
    producers=(_counter, _doubler),
    initial=(Initial(_counter, input=None),),
    triggers=(
        Trigger(
            on=CountReached,
            start=_doubler,
            input=lambda c: {"n": c.event.n},
            policy=PerEvent(),
            name=_Name.DOUBLE_EACH,
        ),
    ),
    termination=quiescence(),
)


async def test_provenance_closure_no_dangling_producer_ids(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    started = [e for e in envs if e["kind"] == "substrate.ProducerStarted"]
    for st in started:
        inst = st["payload"]["producer"]["instance"]
        exp = explain_producer(tmp_path / "run", inst)
        assert exp.instance == inst
        chain = trace_ancestry(tmp_path / "run", inst)
        assert chain[0].instance == inst
        assert chain[-1].cause == "RunStarted"


async def test_explain_producer_links_via_trigger_fired_instance(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    a_doubler = next(
        e
        for e in envs
        if e["kind"] == "substrate.ProducerStarted"
        and e["payload"]["producer"]["kind"] == "doubler"
    )
    inst = a_doubler["payload"]["producer"]["instance"]
    exp = explain_producer(tmp_path / "run", inst)
    assert exp.kind == "doubler"
    assert exp.cause == "TriggerFired"
    assert exp.trigger_id == "double-each"
    assert exp.input_sha256 is not None and exp.input_sha256.startswith("sha256:")
    assert exp.parent is not None


async def test_trace_ancestry_doubler_to_counter_to_run(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    inst = next(
        e["payload"]["producer"]["instance"]
        for e in envs
        if e["kind"] == "substrate.ProducerStarted"
        and e["payload"]["producer"]["kind"] == "doubler"
    )
    chain = trace_ancestry(tmp_path / "run", inst)
    kinds = [c.kind for c in chain]
    assert kinds[0] == "doubler"
    assert "counter" in kinds
    assert chain[-1].cause == "RunStarted"


async def test_explain_producer_accepts_kind_bracket_instance_form(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    inst = next(
        e["payload"]["producer"]["instance"]
        for e in envs
        if e["kind"] == "substrate.ProducerStarted"
    )
    exp = explain_producer(tmp_path / "run", f"counter[{inst}]")
    assert exp.instance == inst


async def test_explain_producer_unknown_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)

    with pytest.raises(ProducerNotFoundError):
        explain_producer(tmp_path / "run", "definitely-not-a-real-instance")


async def test_view_at_matches_state_observed_during_run(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    cr_seqs = [e["seq"] for e in envs if e["kind"] == "CountReached"]
    assert len(cr_seqs) == 3
    at_second = view_at(tmp_path / "run", cr_seqs[1], KindCount("CountReached"))
    assert at_second == 2
    last = max(e["seq"] for e in envs)
    assert view_at(tmp_path / "run", last, KindCount("CountReached")) == 3


async def test_view_at_gives_one_view_the_same_answer_twice(tmp_path):
    counts = kind_count(CountReached)
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    answers = [view_at(tmp_path / "run", last, counts) for _ in range(2)]

    assert answers == [3, 3]


async def test_view_at_folds_every_event_a_producer_emitted(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    emitted = view_at(tmp_path / "run", last, producer_buffer(_doubler))

    assert {event.original for event in emitted} == {1, 2, 3}


async def test_view_at_out_of_range_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    last = max(e["seq"] for e in read_record(tmp_path / "run"))

    with pytest.raises(SequenceOutOfRangeError):
        view_at(tmp_path / "run", last + 100, KindCount("CountReached"))


async def test_decisions_between_filters_substrate_frames(tmp_path):
    await Runtime(tmp_path / "run").run(_doubler_topo)
    envs = list(read_record(tmp_path / "run"))
    last = max(e["seq"] for e in envs)
    decisions = decisions_between(tmp_path / "run", 0, last)
    assert all(d.kind.startswith("substrate.") for d in decisions)
    assert not any(d.kind in ("CountReached", "Doubled") for d in decisions)
    narrow = decisions_between(tmp_path / "run", 0, 1)
    assert all(0 <= d.seq <= 1 for d in narrow)


async def from_list(inp):
    for n in inp["values"]:
        yield CountReached(n=n)


def _perturb_topo(values):
    from_list_producer = Producer(from_list, (CountReached,), name=_Name.COUNTER)
    return Topology(
        producers=(from_list_producer,),
        initial=(Initial(from_list_producer, input={"values": values}),),
        termination=threshold_count("substrate.ProducerCompleted", 1),
    )


async def test_first_divergence_localizes_the_perturbed_decision(tmp_path):
    await Runtime(tmp_path / "a").run(_perturb_topo([1, 2, 3]))
    await Runtime(tmp_path / "b").run(_perturb_topo([1, 2, 99]))
    div = first_divergence(tmp_path / "a", tmp_path / "b")
    assert div is not None
    assert div.kind_a == div.kind_b
    assert div.hash_a != div.hash_b
    a = list(read_record(tmp_path / "a"))
    assert a[div.index]["kind"] in ("substrate.TriggerFired", "CountReached")


async def test_first_divergence_localizes_emission_when_inputs_match(tmp_path):
    async def emit_123(_inp):
        for n in (1, 2, 3):
            yield CountReached(n=n)

    async def emit_129(_inp):
        for n in (1, 2, 9):
            yield CountReached(n=n)

    def topo(factory):
        producer = Producer(factory, (CountReached,), name=_Name.COUNTER)
        return Topology(
            producers=(producer,),
            initial=(Initial(producer, input=None),),
            termination=threshold_count("substrate.ProducerCompleted", 1),
        )

    await Runtime(tmp_path / "a").run(topo(emit_123))
    await Runtime(tmp_path / "b").run(topo(emit_129))
    div = first_divergence(tmp_path / "a", tmp_path / "b")
    assert div is not None
    assert div.hash_a != div.hash_b


async def test_first_divergence_none_for_identical_records(tmp_path):
    await Runtime(tmp_path / "a").run(_perturb_topo([1, 2, 3]))
    envs = list(read_record(tmp_path / "a"))
    assert first_divergence(envs, envs) is None


async def test_first_divergence_none_across_distinct_runs(tmp_path):
    await Runtime(tmp_path / "a").run(_perturb_topo([1, 2, 3]))
    await Runtime(tmp_path / "b").run(_perturb_topo([1, 2, 3]))
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


async def test_first_divergence_prefix_is_localized(tmp_path):
    await Runtime(tmp_path / "a").run(_perturb_topo([1, 2, 3]))
    envs = list(read_record(tmp_path / "a"))
    prefix = envs[:-2]
    div = first_divergence(prefix, envs)
    assert div is not None
    assert div.index == len(prefix)
    assert div.kind_a is None and div.kind_b is not None


def _slow_predicate(ctx):
    time.sleep(0.0005)
    return False


_quarantine_counter = Producer(counter, (CountReached,), name=_Name.COUNTER)
_quarantine_noop = Producer(counter, (CountReached,), name=_Name.NOOP)
_quarantine_topo = Topology(
    producers=(_quarantine_counter, _quarantine_noop),
    initial=(Initial(_quarantine_counter, input=None),),
    triggers=(
        Trigger(
            on=CountReached,
            when=_slow_predicate,
            start=_quarantine_noop,
            input=lambda c: None,
            policy=PerEvent(),
        ),
    ),
    termination=quiescence(),
)


async def test_first_divergence_excludes_measured_us_on_quarantine(tmp_path):
    await Runtime(tmp_path / "a").run(_quarantine_topo)
    await Runtime(tmp_path / "b").run(_quarantine_topo)
    qa = [e for e in read_record(tmp_path / "a") if e["kind"] == "substrate.PredicateQuarantined"]
    qb = [e for e in read_record(tmp_path / "b") if e["kind"] == "substrate.PredicateQuarantined"]
    assert qa and qb and qa[0]["payload"]["reason"] == "budget"
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


def _raising_finalisation_topo():
    producer = Producer(counter, (CountReached,))

    def _boom(ctx):
        raise RuntimeError(f"boom at {uuid.uuid4()}")

    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=TerminationPolicy(
            "finalise_raise",
            lambda c: (
                Decision.FINALISE_RUN
                if c.counts("substrate.ProducerCompleted") >= 1
                else Decision.CONTINUE
            ),
            finalisation=_boom,
        ),
    )


async def test_first_divergence_normalizes_finalisation_payload_dropped(tmp_path):
    await Runtime(tmp_path / "a").run(_raising_finalisation_topo())
    await Runtime(tmp_path / "b").run(_raising_finalisation_topo())
    fa = [e for e in read_record(tmp_path / "a") if e["kind"] == "substrate.RunFinalised"][-1]
    fb = [e for e in read_record(tmp_path / "b") if e["kind"] == "substrate.RunFinalised"][-1]
    assert "finalisation_payload_dropped" in fa["payload"]
    assert (
        fa["payload"]["finalisation_payload_dropped"]
        != fb["payload"]["finalisation_payload_dropped"]
    )
    assert first_divergence(tmp_path / "a", tmp_path / "b") is None


def test_error_sentinel_is_class_preserving():
    from substrate.record.projections.divergence import error_sentinel

    assert error_sentinel("ValueError('boom at /tmp/x')") == "<ValueError>"
    assert error_sentinel("finalisation callback raised: RuntimeError(...)") == "<RuntimeError>"
    assert error_sentinel("no class here") == "<error>"
    assert error_sentinel("KeyError('x')") != error_sentinel("ValueError('x')")
