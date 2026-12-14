# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""cancel-others TerminationPolicy path (kernel §8; F-LIFE-2).

Exercises the runtime CANCEL_OTHERS path: when a subject Producer (an adjudicator)
completes, cancel_all_others cancels the still-running others, which emit
substrate.ProducerCancelled on the log; the run continues to quiescence and finalises. The
subject is spared. This is the cancellation observability R-1 demonstrates."""

import asyncio
from enum import StrEnum

import pytest
from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.trigger import Once
from substrate.termination.recipes import all_completed, any_of, cancel_all_others
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger


class Candidate(Struct, frozen=True):
    who: str


class Verdict(Struct, frozen=True):
    pass


def _slow_candidate(name: str):
    async def cand(_input):
        yield Candidate(who=name)
        await asyncio.sleep(30)
        yield Candidate(who=name + "-late")  # pragma: no cover - never reached

    return cand


async def _adjudicator(_input):
    yield Verdict()


class _Kind(StrEnum):
    CAND0 = "cand0"
    CAND1 = "cand1"
    CAND2 = "cand2"
    ADJ = "adj"


def _ensemble_topo_value() -> Topology:
    cands = tuple(
        Producer(_slow_candidate(f"c{i}"), (Candidate,), name=k)
        for i, k in enumerate((_Kind.CAND0, _Kind.CAND1, _Kind.CAND2))
    )
    adj = Producer(_adjudicator, (Verdict,), name=_Kind.ADJ)
    return Topology(
        producers=(*cands, adj),
        initial=tuple(Initial(c, input=None) for c in cands),
        triggers=(
            Trigger(
                on=Candidate,
                start=adj,
                input=lambda ctx: None,
                policy=Once(),
            ),
        ),
        termination=any_of(
            cancel_all_others(
                lambda c: (
                    c.event is not None
                    and getattr(c.event, "kind", "") == "substrate.ProducerCompleted"
                    and isinstance(getattr(c.event, "payload", None), dict)
                    and c.event.payload.get("producer", {}).get("kind") == "adj"
                )
            ),
            all_completed(),
        ),
    )


_ensemble_topo = _ensemble_topo_value()


@pytest.mark.timeout(15)
async def test_cancel_all_others_cancels_candidates_spares_adjudicator(tmp_path):
    result = await Runtime(tmp_path / "run").run(_ensemble_topo)
    assert result.status == "finalised"
    envs = list(read_record(tmp_path / "run"))
    cancelled = [e for e in envs if e["kind"] == "substrate.ProducerCancelled"]
    cancelled_kinds = sorted(e["payload"]["producer"]["kind"] for e in cancelled)
    assert cancelled_kinds == ["cand0", "cand1", "cand2"]
    assert not any(e["payload"]["producer"]["kind"] == "adj" for e in cancelled)
    adj_completed = [
        e
        for e in envs
        if e["kind"] == "substrate.ProducerCompleted" and e["payload"]["producer"]["kind"] == "adj"
    ]
    assert len(adj_completed) == 1
    tm = [e for e in envs if e["kind"] == "substrate.TerminationMatched"]
    assert any(e["payload"]["decision"] == "cancel-others" for e in tm)
    assert envs[-1]["kind"] == "substrate.RunFinalised"


@pytest.mark.timeout(15)
async def test_cancel_others_idempotent_no_vacuous_match(tmp_path):
    await Runtime(tmp_path / "run").run(_ensemble_topo)
    envs = list(read_record(tmp_path / "run"))
    co = [
        e
        for e in envs
        if e["kind"] == "substrate.TerminationMatched"
        and e["payload"]["decision"] == "cancel-others"
    ]
    assert len(co) == 1
