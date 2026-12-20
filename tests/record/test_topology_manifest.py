# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the `TopologyManifest` a run writes and its `initial_producers` field."""

import json
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.event.kinds import RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate.record.exceptions import RecordIncompleteError
from substrate.event.lifecycle import INITIAL_TRIGGER_ID, TopologyManifest
from substrate.record.projections.graph import topology_graph
from substrate.record.read_model import Record
from tests.record.record_topologies import TOPOLOGIES, committed_record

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


def test_a_present_field_is_read_and_not_the_firings() -> None:
    frames = list(read_record(committed_record("fan_out_and_cancel")))
    frames[0]["payload"]["topology"]["initial_producers"] = []

    record = Record.of(frames)

    assert _initial_firings(record)
    assert record.topology().initial_producers == []
    assert not any(n.is_initial for n in topology_graph(record).producers)


def test_no_run_started_is_a_typed_error() -> None:
    with pytest.raises(RecordIncompleteError):
        Record.of([{"seq": 0, "kind": "NotARunStart", "payload": {}}]).topology()


def _signals(repository_root: Path, name: str) -> dict[str, Any]:
    return json.loads((repository_root / "process" / "signals" / name).read_text())


def test_the_vocabulary_names_the_fields_of_run_started(repository_root: Path) -> None:
    current = _signals(repository_root, "current.json")

    tag = next(t for t in current["tags"] if t["name"] == RUN_STARTED)

    notes = {field["field"]: field["note"] for field in tag["payload"]}
    assert current["version"] == "0.8" and current["prior_version"] == "0.7"
    assert "initial_producers" in notes["topology"]
    assert "previous_run_id" in notes


@pytest.mark.parametrize(
    ("proposal_id", "kind", "version"),
    [
        ("P-MANIFEST-INITIAL-PRODUCERS", "PAYLOAD_FIELD_PROPOSED", "0.7"),
        ("P-RUNSTARTED-PREVIOUS-RUN-ID", "PAYLOAD_FIELD_PROPOSED", "0.8"),
        ("P-RUN-BOUNDARY-PER-RUN", "INVARIANT_PROPOSED", "0.8"),
    ],
)
def test_a_proposal_for_run_started_is_ratified(
    repository_root: Path, proposal_id: str, kind: str, version: str
) -> None:
    proposals = _signals(repository_root, "proposals.json")["proposals"]

    entry = next(p for p in proposals if p["id"] == proposal_id)

    assert entry["kind"] == kind
    assert entry["ratified"] is True and entry["ratified_into"] == version


def test_a_record_is_stamped_with_the_vocabulary_of_the_library() -> None:
    record = Record.open(committed_record("fan_out_and_cancel"))

    run_started = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)

    assert VOCAB_VERSION == "0.8"
    assert run_started["payload"]["config"]["vocab_version"] == "0.8"
