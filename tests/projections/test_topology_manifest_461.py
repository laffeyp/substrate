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
import re
from pathlib import Path
from typing import Any

import msgspec
import pytest

from substrate import api
from substrate.kernel.constants import INITIAL_TRIGGER_ID, RUN_STARTED, TRIGGER_FIRED, VOCAB_VERSION
from substrate.kernel.errors import RecordIncompleteError
from substrate.kernel.event import TopologyManifest
from substrate import record as graph_module
from substrate.record import topology_graph
from substrate.kernel.log.read_model import Record
from substrate import topologies as bundled

_ROOT = Path(__file__).resolve().parent.parent.parent
_ALL = sorted(bundled.names())


def _initial_firings(record: Record) -> list[str]:
    """The `__initial__` TriggerFired factories in seq order, read off the frames (the inference
    `topology_graph` used before the manifest carried the field)."""
    return [
        e["payload"]["factory"]
        for e in record.events_raw()
        if e["kind"] == TRIGGER_FIRED and e["payload"].get("trigger_id") == INITIAL_TRIGGER_ID
    ]


@pytest.mark.parametrize("name", ["code_review", "natural_conversation"])
async def test_fresh_run_manifest_initial_producers_equal_topology_initial(
    name: str, tmp_path: Path
) -> None:
    topology = bundled.BUNDLED[name]()
    await api.Runtime(tmp_path / "rec").run(topology)
    manifest = Record.open(tmp_path / "rec").topology()
    assert isinstance(manifest, TopologyManifest)
    assert manifest.initial_producers == [i.producer.kind for i in topology.initial]
    assert manifest.initial_producers  # a topology has at least one initial


@pytest.mark.parametrize("name", _ALL)
def test_committed_record_manifest_roundtrips_and_matches_initial_firings(name: str) -> None:
    """The writer's output is exactly what the Struct encodes: decoding a committed manifest and
    re-encoding it gives back the recorded dict (one schema, nothing the Struct drops), and the
    field restates the record's own `__initial__` firings."""
    record = Record.open(bundled.record_path(name))
    manifest = record.topology()
    raw_topology = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)["payload"][
        "topology"
    ]
    assert msgspec.to_builtins(manifest) == raw_topology
    assert manifest.initial_producers == _initial_firings(record)


@pytest.mark.parametrize("name", _ALL)
def test_is_initial_matches_the_old_inference(name: str) -> None:
    """Same graph, new source: `is_initial` from `initial_producers` equals membership in the
    `__initial__` firings, for every Producer of every committed record."""
    record = Record.open(bundled.record_path(name))
    inferred = set(_initial_firings(record))
    graph = topology_graph(record)
    assert {n.kind: n.is_initial for n in graph.producers} == {
        pk.kind: pk.kind in inferred for pk in record.topology().producer_kinds
    }
    assert any(n.is_initial for n in graph.producers)


def test_topology_graph_takes_record_path_and_envelopes_and_keeps_no_inference() -> None:
    path = bundled.record_path("code_review")
    assert topology_graph(Record.open(path)) == topology_graph(path)
    assert topology_graph(path) == topology_graph(list(api.read_record(path)))
    # Stage 12 folded record_graph.py, record_inspect.py, record_narrate.py into one
    # record.py; this guard slices out only the graph section (between the graph marker
    # and the next section marker) so the inspection/narration imports elsewhere in the
    # merged file do not false-positive the check. The invariant is unchanged: the graph
    # projection must not re-infer initial firings.
    full = Path(graph_module.__file__).read_text()
    graph_marker = "# Graph projections (was record_graph.py)"
    next_marker = "# Inspection + divergence (was record_inspect.py)"
    start = full.index(graph_marker)
    end = full.index(next_marker)
    source = full[start:end]
    assert "record: Any" not in source
    assert "INITIAL_TRIGGER_ID" not in source  # the inference imported the constant
    assert not re.search(r"load_envelopes|_initial_firings|set\[str\]", source)


@pytest.mark.parametrize("name", _ALL)
def test_a_fieldless_manifest_keeps_the_old_inference(name: str) -> None:
    """A record written before v0.7 has no `initial_producers`. `Record.topology()` fills it from
    the `__initial__` firings, so `topology_graph` gives the same graph the inference gave (and
    the same graph as the with-field record, whose field restates those firings)."""
    path = bundled.record_path(name)
    frames = list(api.read_record(path))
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
    """A v0.7 manifest states its initials; the firings are not consulted, so an empty list a run
    wrote is empty (absent and empty differ) even where `__initial__` frames exist."""

    def _boom(self: Record) -> list[str]:
        raise AssertionError("inference ran for a manifest that states initial_producers")

    monkeypatch.setattr(Record, "_initial_firings", _boom)
    path = bundled.record_path("code_review")
    assert topology_graph(path).producers  # field present: no inference
    frames = list(api.read_record(path))
    frames[0]["payload"]["topology"]["initial_producers"] = []
    record = Record.of(frames)
    assert record.topology().initial_producers == []
    assert not any(n.is_initial for n in topology_graph(record).producers)


def test_no_run_started_is_a_typed_error() -> None:
    with pytest.raises(RecordIncompleteError):
        Record.of([{"seq": 0, "kind": "NotARunStart", "payload": {}}]).topology()


def test_vocabulary_is_v07_with_the_ratified_proposal_and_the_stamp_stays_04() -> None:
    signals = _ROOT / "process" / "signals"
    current = json.loads((signals / "current.json").read_text())
    assert current["version"] == "0.7" and current["prior_version"] == "0.6"
    runstarted = next(t for t in current["tags"] if t["name"] == "substrate.RunStarted")
    topology_note = next(f["note"] for f in runstarted["payload"] if f["field"] == "topology")
    assert "initial_producers" in topology_note
    proposals: list[dict[str, Any]] = json.loads((signals / "proposals.json").read_text())[
        "proposals"
    ]
    entry = next(p for p in proposals if p["id"] == "P-MANIFEST-INITIAL-PRODUCERS")
    assert entry["kind"] == "PAYLOAD_FIELD_PROPOSED"
    assert entry["ratified"] is True and entry["ratified_into"] == "0.7"
    assert VOCAB_VERSION == "0.4"
    record = Record.open(bundled.record_path("code_review"))
    run_started = next(e for e in record.events_raw() if e["kind"] == RUN_STARTED)
    assert run_started["payload"]["config"]["vocab_version"] == "0.4"
