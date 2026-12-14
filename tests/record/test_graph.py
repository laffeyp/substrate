# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Graph-projection tests (Wave 12 prep): topology_graph (static structure) and run_graph
(dynamic run-as-graph). Both are pure read-only projections — same record, same graph; they
accept a root path or an iterable of envelopes; they cite seqs. These pin the structure/edges,
the spawn forest with lifecycle spans, the concurrency the spans encode, and the edge cases
(a still-running instance, a record with no manifest).
"""

import pathlib

from substrate.record.record_reader import read_record
from substrate._support.errors import RecordIncompleteError, SubstrateError
from substrate.record.projections.graph import run_graph, topology_graph
from tests.record.support import committed_record

FAN_OUT = committed_record("fan_out_and_cancel")
ROUND_ROBIN = committed_record("round_robin")


def test_topology_graph_nodes_and_roots() -> None:
    g = topology_graph(FAN_OUT)
    by_kind = {n.kind: n for n in g.producers}
    assert set(by_kind) == {
        "scout-alpha",
        "scout-beta",
        "scout-gamma",
        "scout-delta",
        "scout-epsilon",
        "judge",
    }
    assert by_kind["scout-alpha"].is_initial is True
    assert by_kind["judge"].is_initial is False
    assert by_kind["scout-alpha"].emits == ("Finding",)
    assert by_kind["judge"].emits == ("Ruling",)


def test_topology_graph_is_initial_is_correct_for_a_cyclic_topology() -> None:
    g = topology_graph(ROUND_ROBIN)
    by_kind = {n.kind: n for n in g.producers}
    assert by_kind["speaker-1"].is_initial is True
    assert by_kind["speaker-2"].is_initial is False
    assert sum(n.is_initial for n in g.producers) == 1


def test_topology_graph_trigger_edges() -> None:
    g = topology_graph(FAN_OUT)
    adj = next(t for t in g.triggers if t.id == "judge-on-finding")
    assert adj.starts == "judge"
    assert adj.on == ("Finding",)
    assert adj.policy == "Once"


def test_topology_graph_routes_and_views() -> None:
    g = topology_graph(ROUND_ROBIN)
    slots = {r.slot for r in g.routes}
    assert slots == {"latest"}
    assert "transcript" in g.views
    assert g.termination


def test_topology_graph_no_manifest_raises_typed_error() -> None:
    try:
        topology_graph([{"seq": 0, "kind": "NotARunStart", "payload": {}}])
    except RecordIncompleteError as e:
        assert "RunStarted" in str(e)
        assert isinstance(e, SubstrateError)
    else:
        raise AssertionError("expected RecordIncompleteError for a record with no manifest")


def test_topology_graph_accepts_path_and_iterable() -> None:
    from_path = topology_graph(FAN_OUT)
    from_iter = topology_graph(list(read_record(FAN_OUT)))
    assert from_path == from_iter


def test_run_graph_spawn_forest() -> None:
    g = run_graph(FAN_OUT)
    assert g.status == "finalised" and g.final_reason is None and g.paused_on is None
    by_kind = {i.kind: i for i in g.instances}
    assert len(g.instances) == 6
    scout = by_kind["scout-alpha"]
    assert scout.trigger_id == "__initial__" and scout.parent is None
    assert scout.status == "completed" and scout.emitted == ("Finding",)
    judge = by_kind["judge"]
    assert judge.trigger_id == "judge-on-finding" and judge.parent is not None
    assert judge.emitted == ("Ruling",)
    assert by_kind["scout-delta"].status == "cancelled"
    assert by_kind["scout-epsilon"].emitted == ()


def test_run_graph_carries_the_firing_anchor() -> None:
    g = run_graph(FAN_OUT)
    judge = next(i for i in g.instances if i.kind == "judge")
    assert judge.fired_seq is not None and judge.started_seq is not None
    assert judge.fired_seq < judge.started_seq
    for i in g.instances:
        if i.fired_seq is not None and i.started_seq is not None:
            assert i.fired_seq <= i.started_seq


def test_run_graph_is_in_spawn_order() -> None:
    seqs = [i.started_seq for i in run_graph(FAN_OUT).instances]
    assert seqs == sorted(s for s in seqs if s is not None)


def test_run_graph_spans_encode_concurrency() -> None:
    g = run_graph(FAN_OUT)
    spans = [
        (i.started_seq, i.ended_seq)
        for i in g.instances
        if i.started_seq is not None and i.ended_seq is not None
    ]
    max_concurrent = 0
    for s, _ in spans:
        active = sum(1 for a, b in spans if a <= s <= b)
        max_concurrent = max(max_concurrent, active)
    assert max_concurrent > 1


_RUN_STARTED_PAYLOAD = {
    "run_id": "R",
    "topology": {
        "producer_kinds": [],
        "triggers": [],
        "routes": [],
        "views": [],
        "policies": [],
        "exports": {},
    },
    "baseline": None,
    "config": {},
}


def _fired(instance: str, factory: str) -> dict[str, object]:
    return {
        "trigger_id": "__initial__",
        "firing_key": None,
        "factory": factory,
        "instance": instance,
        "input_sha256": "0" * 64,
        "resolved_input": None,
    }


def test_run_graph_running_instance_has_no_end() -> None:
    envs = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "worker"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "worker", "instance": "i1", "parent": None}},
        },
    ]
    g = run_graph(envs)
    (inst,) = g.instances
    assert inst.status == "running" and inst.ended_seq is None and inst.started_seq == 2
    assert g.status == "incomplete"


def test_run_graph_paused_run_is_distinct_from_running() -> None:
    envs = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TerminationMatched",
            "payload": {
                "policy": "p",
                "decision": "pause-await-input",
                "resume_condition": "OperatorOverride",
            },
        },
    ]
    g = run_graph(envs)
    assert g.status == "paused"
    assert g.paused_on == "OperatorOverride"


def test_run_graph_started_not_ended_is_interrupted_in_a_finished_run() -> None:
    env = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "w"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "w", "instance": "i1", "parent": None}},
        },
        {"seq": 3, "kind": "substrate.RunFinalised", "payload": {}},
    ]
    g = run_graph(env)
    assert g.status == "finalised"
    assert g.instances[0].status == "interrupted"


def test_run_graph_run_level_failure_is_status_failed() -> None:
    for reason in ("kernel_error", "stuck_quiescent", "view_failure"):
        env = [
            {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
            {"seq": 1, "kind": "substrate.RunFinalised", "payload": {"reason": reason}},
        ]
        g = run_graph(env)
        assert g.status == "failed", reason
        assert g.final_reason == reason


def test_run_graph_clean_finalise_with_producer_failures_is_still_finalised() -> None:
    env = [
        {"seq": 0, "kind": "substrate.RunStarted", "payload": _RUN_STARTED_PAYLOAD},
        {
            "seq": 1,
            "kind": "substrate.TriggerFired",
            "payload": _fired("i1", "w"),
        },
        {
            "seq": 2,
            "kind": "substrate.ProducerStarted",
            "payload": {"producer": {"kind": "w", "instance": "i1", "parent": None}},
        },
        {
            "seq": 3,
            "kind": "substrate.ProducerFailed",
            "payload": {
                "producer": {"kind": "w", "instance": "i1", "parent": None},
                "error": "boom",
            },
        },
        {"seq": 4, "kind": "substrate.RunFinalised", "payload": {}},
    ]
    g = run_graph(env)
    assert g.status == "finalised"
    assert g.instances[0].status == "failed"


def test_run_graph_is_deterministic() -> None:
    a, b = run_graph(FAN_OUT), run_graph(FAN_OUT)
    assert a == b


def test_run_graph_accepts_path_and_iterable(tmp_path: pathlib.Path) -> None:
    from_path = run_graph(FAN_OUT)
    from_iter = run_graph(list(read_record(FAN_OUT)))
    assert from_path == from_iter
