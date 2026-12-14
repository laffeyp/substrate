# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Replay engine tests (technical §12): Level 1 (stream/counts), Level 2 (input-hash
verification, D-5), Level 3(a) precondition gate (honest refusal), Level 3(b) deferred."""

from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import PerEvent
from substrate.record.replay import assert_replayable, replay
from substrate.termination.recipes import threshold_count
from substrate.termination.policy import quiescence
from substrate._support.limits import BLOB_THRESHOLD_BYTES
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.record.replay import ReplayError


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


class _TriggerId(StrEnum):
    DOUBLE_EACH = "double-each"
    BIG = "big"


_counter = Producer(counter, (CountReached,), deterministic=True)
_doubler = Producer(doubler, (Doubled,), deterministic=True)

_det_topo = Topology(
    producers=(_counter, _doubler),
    initial=(Initial(_counter, input=None),),
    triggers=(
        Trigger(
            on=CountReached,
            when=lambda ctx: True,
            start=_doubler,
            input=lambda ctx: {"n": ctx.event.n},
            policy=PerEvent(),
            name=_TriggerId.DOUBLE_EACH,
        ),
    ),
    termination=quiescence(),
)

_nondet_counter = Producer(counter, (CountReached,))
_nondet_topo = Topology(
    producers=(_nondet_counter,),
    initial=(Initial(_nondet_counter, input=None),),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


async def test_level1_reconstructs_stream_and_counts(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    r = replay(tmp_path / "run", level="1")
    assert r.level == "1"
    assert r.complete is True
    assert r.counts["CountReached"] == 3
    assert r.counts["Doubled"] == 3
    assert r.counts["substrate.RunStarted"] == 1
    assert r.frame_count == len(list(read_record(tmp_path / "run")))


async def test_level2_verifies_every_trigger_fired_input_hash(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    r = replay(tmp_path / "run", level="2")
    assert r.level == "2"
    assert r.decisions_verified == 4
    assert r.mismatches == ()


async def test_level2_detects_a_tampered_input_hash(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    envs = list(read_record(tmp_path / "run"))
    for e in envs:
        if (
            e["kind"] == "substrate.TriggerFired"
            and e["payload"].get("trigger_id") == "double-each"
        ):
            e["payload"]["input_sha256"] = "sha256:" + "0" * 64
            break
    r = replay(envs, level="2")
    assert len(r.mismatches) == 1
    assert r.mismatches[0].recorded == "sha256:" + "0" * 64


async def test_level2_flags_a_malformed_firing_missing_both_input_fields(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    envs = list(read_record(tmp_path / "run"))
    for e in envs:
        if e["kind"] == "substrate.TriggerFired":
            e["payload"].pop("resolved_input", None)
            e["payload"].pop("input_blob", None)
            break
    r = replay(envs, level="2")
    assert len(r.mismatches) == 1
    assert r.mismatches[0].recomputed == "<no-input-field>"


async def test_level2_handles_blob_offloaded_input(tmp_path):
    _big_topo = Topology(
        producers=(_counter, _doubler),
        initial=(Initial(_counter, input=None),),
        triggers=(
            Trigger(
                on=CountReached,
                when=lambda ctx: True,
                start=_doubler,
                input=lambda ctx: {"n": 1, "pad": "z" * (BLOB_THRESHOLD_BYTES + 1)},
                policy=PerEvent(),
                name=_TriggerId.BIG,
            ),
        ),
        termination=quiescence(),
    )

    await Runtime(tmp_path / "run").run(_big_topo)
    envs = list(read_record(tmp_path / "run"))
    assert any(e["kind"] == "substrate.TriggerFired" and "input_blob" in e["payload"] for e in envs)
    r = replay(tmp_path / "run", level="2")
    assert r.mismatches == ()


async def test_level3a_preconditions_ok_for_deterministic_3a_ceiling(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    r = replay(tmp_path / "run", level="3a")
    assert r.preconditions_ok is True
    assert r.refusal_reason is None
    assert_replayable(tmp_path / "run", "3a")


async def test_level3a_refuses_nondeterministic_producer(tmp_path):
    await Runtime(tmp_path / "run").run(_nondet_topo)
    r = replay(tmp_path / "run", level="3a")
    assert r.preconditions_ok is False
    assert "non-deterministic" in r.refusal_reason
    with pytest.raises(ReplayError):
        assert_replayable(tmp_path / "run", "3a")


async def test_level3b_is_deferred_not_faked(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    with pytest.raises(NotImplementedError):
        replay(tmp_path / "run", level="3b")


async def test_unknown_level_raises(tmp_path):
    await Runtime(tmp_path / "run").run(_det_topo)
    with pytest.raises(ReplayError):
        replay(tmp_path / "run", level="9")  # type: ignore[arg-type]
