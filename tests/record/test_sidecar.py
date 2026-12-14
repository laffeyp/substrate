# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Off-bus sidecar tests (technical §3.8, §6.4; conformance check 14).

The load-bearing property is DIAGNOSTIC INVARIANCE (check 14): enabling the diagnostic
sidecar (or writer-stats) leaves the bus log bit-identical. Wall-clock `t` is the only
per-run-varying envelope field (excluded from D-8); the bit-identity comparison is over
every frame with `t` normalized out — kind, seq, schema, producer, payload, crc-modulo-t
must be identical whether diagnostics are on or off."""

from enum import StrEnum

from msgspec import Struct

from substrate.record.record_reader import read_record
from substrate.record.sidecar import read_sidecar
from substrate.runtime.execution import Runtime
from substrate.record.projections.divergence import first_divergence
from substrate.termination.recipes import threshold_count
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.trigger import Trigger
from substrate.trigger import PerEvent


class CountReached(Struct, frozen=True):
    n: int


async def counter(_input):
    for n in range(1, 6):
        yield CountReached(n=n)


async def noop(_input):
    for n in range(1, 6):
        yield CountReached(n=n)


class _TriggerName(StrEnum):
    NEVER = "never"


_counter = Producer(counter, (CountReached,))
_noop = Producer(noop, (CountReached,))

_topo = Topology(
    producers=(_counter, _noop),
    initial=(Initial(_counter, input=None),),
    triggers=(
        Trigger(
            on=CountReached,
            when=lambda c: False,
            start=_noop,
            input=lambda c: None,
            name=_TriggerName.NEVER,
            policy=PerEvent(),
        ),
    ),
    termination=threshold_count("substrate.ProducerCompleted", 1),
)


def _kinds_and_payloads(root):
    return [(e["kind"], e["payload"]) for e in read_record(root)]


async def test_diagnostic_invariance_bus_bit_identical_on_off(tmp_path):
    await Runtime(tmp_path / "off").run(_topo)
    await Runtime(tmp_path / "on", diagnostics=True).run(_topo)
    assert first_divergence(tmp_path / "off", tmp_path / "on") is None
    off = _kinds_and_payloads(tmp_path / "off")
    on = _kinds_and_payloads(tmp_path / "on")
    assert [k for k, _ in off] == [k for k, _ in on]


async def test_diagnostics_off_writes_no_sidecar(tmp_path):
    await Runtime(tmp_path / "off").run(_topo)
    assert not (tmp_path / "off" / "sidecar" / "diagnostics.jsonl").exists()


async def test_diagnostics_on_records_non_firing_evals_off_bus(tmp_path):
    await Runtime(tmp_path / "on", diagnostics=True).run(_topo)
    diag = read_sidecar(tmp_path / "on" / "sidecar" / "diagnostics.jsonl")
    evals = [d for d in diag if d.get("predicate_id") == "never"]
    assert len(evals) == 5
    assert all("observed_seq" in d and "seq" not in d for d in evals)
    assert all(d["result"] is False for d in evals)
    assert not any(
        str(e["kind"]).startswith("substrate.Predicate") and "diagnostic" in str(e).lower()
        for e in read_record(tmp_path / "on")
    )


async def test_writer_stats_on_off_bus_bit_identical_and_samples(tmp_path):
    await Runtime(tmp_path / "off").run(_topo)
    await Runtime(tmp_path / "on", writer_stats=True).run(_topo)
    assert first_divergence(tmp_path / "off", tmp_path / "on") is None
    assert not (tmp_path / "off" / "sidecar" / "writer_stats.jsonl").exists()
    stats = read_sidecar(tmp_path / "on" / "sidecar" / "writer_stats.jsonl")
    assert stats and all("admission_depth" in s and "seq" not in s for s in stats)
