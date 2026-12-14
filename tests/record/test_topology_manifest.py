# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 461 (stage 10, B1): one `TopologyManifest` Struct for writer and reader, with the
`initial_producers` field (vocabulary v0.7, `P-MANIFEST-INITIAL-PRODUCERS`).

The checks: the Struct `Runtime` writes is the one `Record.topology()` decodes (round-trips every
committed record exactly); `initial_producers` equals `Topology.initial`'s kinds and the kinds of
the record's own `__initial__` firings; `topology_graph`'s `is_initial` equals what the old
inference from those firings gave; the vocabulary is v0.7 with the ratified proposal while the
emitted stamp stays 0.4; a record written before v0.7 decodes with the field empty.
"""

import json
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate._support.limits import INITIAL_TRIGGER_ID
from substrate._support.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate._support.errors import RecordIncompleteError
from substrate.runtime.lifecycle_events import TopologyManifest
from substrate.record.projections.graph import topology_graph
from substrate.record.read_model import Record
from tests.record.support import TOPOLOGIES, committed_record

_ALL = sorted(TOPOLOGIES)


def _initial_firings(record: Record) -> list[str]:
    return [
        e["payload"]["factory"]
        for e in record.events_raw()
        if e["kind"] == TRIGGER_FIRED and e["payload"].get("trigger_id") == INITIAL_TRIGGER_ID
    ]


@pytest.mark.parametrize("name", ["fan_out_and_cancel", "round_robin"])
async def test_fresh_run_manifest_initial_producers_equal_topology_initial(
    name: str, tmp_path: Path
) -> None:
    topology = TOPOLOGIES[name]()
    await Runtime(tmp_path / "rec").run(topology)
    manifest = Record.open(tmp_path / "rec").topology()
    assert isinstance(manifest, TopologyManifest)
    assert manifest.initial_producers == [i.producer.kind for i in topology.initial]
    assert manifest.initial_producers


@pytest.mark.parametrize("name", _ALL)
def test_committed_record_manifest_roundtrips_and_matches_initial_firings(name: str) -> None:
    record = Record.open(committed_record(name))
    manifest = record.topology()
    raw_topology = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)["payload"][
        "topology"
    ]
    assert msgspec.to_builtins(manifest) == raw_topology
    assert manifest.initial_producers == _initial_firings(record)


@pytest.mark.parametrize("name", _ALL)
def test_is_initial_matches_the_old_inference(name: str) -> None:
    record = Record.open(committed_record(name))
    inferred = set(_initial_firings(record))
    graph = topology_graph(record)
    assert {n.kind: n.is_initial for n in graph.producers} == {
        pk.kind: pk.kind in inferred for pk in record.topology().producer_kinds
    }
    assert any(n.is_initial for n in graph.producers)


def test_topology_graph_takes_record_path_and_envelopes_and_keeps_no_inference() -> None:
    path = committed_record("fan_out_and_cancel")
    assert topology_graph(Record.open(path)) == topology_graph(path)
    assert topology_graph(path) == topology_graph(list(read_record(path)))


@pytest.mark.parametrize("name", _ALL)
def test_a_fieldless_manifest_keeps_the_old_inference(name: str) -> None:
    path = committed_record(name)
    frames = list(read_record(path))
    with_field = topology_graph(frames)
    del frames[0]["payload"]["topology"]["initial_producers"]
    old = Record.of(frames)
    inferred = _initial_firings(old)
    assert old.topology().initial_producers == inferred
    graph = topology_graph(old)
    assert {n.kind for n in graph.producers if n.is_initial} == set(inferred)
    assert any(n.is_initial for n in graph.producers)
    assert graph == with_field


def test_a_present_field_is_read_without_inferring(monkeypatch: pytest.MonkeyPatch) -> None:

    def _boom(self: Record) -> list[str]:
        raise AssertionError("inference ran for a manifest that states initial_producers")

    monkeypatch.setattr(Record, "_initial_firings", _boom)
    path = committed_record("fan_out_and_cancel")
    assert topology_graph(path).producers
    frames = list(read_record(path))
    frames[0]["payload"]["topology"]["initial_producers"] = []
    record = Record.of(frames)
    assert record.topology().initial_producers == []
    assert not any(n.is_initial for n in topology_graph(record).producers)


def test_no_run_started_is_a_typed_error() -> None:
    with pytest.raises(RecordIncompleteError):
        Record.of([{"seq": 0, "kind": "NotARunStart", "payload": {}}]).topology()


def test_vocabulary_is_v08_with_its_ratified_proposals_and_the_stamp_is_08(
    repository_root: Path,
) -> None:
    signals = repository_root / "process" / "signals"
    current = json.loads((signals / "current.json").read_text())
    assert current["version"] == "0.8" and current["prior_version"] == "0.7"
    runstarted = next(t for t in current["tags"] if t["name"] == "substrate.RunStarted")
    topology_note = next(f["note"] for f in runstarted["payload"] if f["field"] == "topology")
    assert "initial_producers" in topology_note
    proposals: list[dict[str, Any]] = json.loads((signals / "proposals.json").read_text())[
        "proposals"
    ]
    entry = next(p for p in proposals if p["id"] == "P-MANIFEST-INITIAL-PRODUCERS")
    assert entry["kind"] == "PAYLOAD_FIELD_PROPOSED"
    assert entry["ratified"] is True and entry["ratified_into"] == "0.7"
    for proposal_id in ("P-RUNSTARTED-PREVIOUS-RUN-ID", "P-RUN-BOUNDARY-PER-RUN"):
        ratified = next(p for p in proposals if p["id"] == proposal_id)
        assert ratified["ratified"] is True and ratified["ratified_into"] == "0.8"
    assert any(field["field"] == "previous_run_id" for field in runstarted["payload"])
    assert VOCAB_VERSION == "0.8"
    record = Record.open(committed_record("fan_out_and_cancel"))
    run_started = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)
    assert run_started["payload"]["config"]["vocab_version"] == "0.8"
