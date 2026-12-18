# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the narration projection that renders a run record as lines of prose."""

from substrate.record.record_reader import read_record
from substrate.record.projections.narration import narrate, narration_summary
from tests.record.frames import build_frame
from tests.record.record_topologies import committed_record

REC = committed_record("fan_out_and_cancel")


def test_narrate_suppresses_lifecycle_noise_by_default() -> None:
    kinds = {line.kind for line in narrate(REC)}
    assert "substrate.RunStarted" in kinds
    assert "substrate.TriggerFired" in kinds
    assert "substrate.TerminationMatched" in kinds
    assert "substrate.RunFinalised" in kinds
    assert "Finding" in kinds
    assert "substrate.ProducerStarted" not in kinds
    assert "substrate.ProducerCompleted" not in kinds
    assert "substrate.InjectionApplied" not in kinds


def test_lifecycle_flag_restores_the_bracketing() -> None:
    kinds = {line.kind for line in narrate(REC, lifecycle=True)}
    assert "substrate.ProducerStarted" in kinds
    assert "substrate.ProducerCompleted" in kinds
    default_seqs = {line.seq for line in narrate(REC)}
    full_seqs = {line.seq for line in narrate(REC, lifecycle=True)}
    assert default_seqs < full_seqs


def test_seqs_are_in_log_order() -> None:
    seqs = [line.seq for line in narrate(REC, lifecycle=True)]
    assert seqs == sorted(seqs)


def test_application_event_renders_producer_kind_and_fields() -> None:
    finding = next(line for line in narrate(REC) if line.kind == "Finding")
    assert finding.text.startswith("scout-")
    assert "-> Finding" in finding.text
    assert "member=" in finding.text and "severity=" in finding.text


def test_trigger_and_termination_and_finalise_prose() -> None:
    texts = {line.kind: line.text for line in narrate(REC)}
    assert texts["substrate.RunStarted"].startswith("Run started")
    assert "starts " in texts["substrate.TriggerFired"]
    assert texts["substrate.TerminationMatched"].startswith("Termination matched:")
    assert texts["substrate.RunFinalised"] == "Run finalised."
    cancel = next(line for line in narrate(REC) if line.kind == "substrate.ProducerCancelled")
    assert cancel.text.endswith("cancelled.") and cancel.text.startswith("scout-")


def test_determinism_no_wallclock_leak() -> None:
    a = [(line.seq, line.text) for line in narrate(REC, lifecycle=True)]
    b = [(line.seq, line.text) for line in narrate(REC, lifecycle=True)]
    assert a == b
    assert all("'t':" not in text and "t=" not in text for _, text in a)


def test_accepts_root_path_and_iterable_equivalently() -> None:
    from_path = [(line.seq, line.text) for line in narrate(REC)]
    envelopes = list(read_record(REC))
    from_iter = [(line.seq, line.text) for line in narrate(envelopes)]
    assert from_path == from_iter


def test_narrate_does_not_mutate_input_envelopes() -> None:
    envelopes = list(read_record(REC))
    import copy

    before = copy.deepcopy(envelopes)
    _ = list(narrate(envelopes, lifecycle=True))
    assert envelopes == before


def test_summary_tally_matches_the_record() -> None:
    s = narration_summary(REC)
    assert s.finalised is True
    assert s.final_reason is None
    assert s.producers_started == s.producers_completed + s.producers_cancelled
    assert s.producers_failed == 0
    assert s.input_build_failures == 0
    assert s.predicate_quarantines == 0
    assert s.invalid_emissions == 0
    assert s.application_events.get("Finding", 0) >= 1
    assert s.application_events.get("Ruling", 0) >= 1


def _ref(kind: str) -> dict[str, object]:
    return {"kind": kind, "instance": "01ABC", "parent": None}


def test_producer_failed_renders_prominently() -> None:
    failed = build_frame(
        3,
        "substrate.ProducerFailed",
        {"producer": _ref("solver"), "error": "RuntimeError('boom')"},
    )
    (line,) = narrate([failed])
    assert line.text == "solver FAILED: RuntimeError('boom')"


def test_input_build_failed_renders_the_trigger_and_error() -> None:
    failed = build_frame(
        4,
        "substrate.InputBuildFailed",
        {"trigger_id": "after-3", "firing_key": "k1", "error": "KeyError('x')"},
    )
    (line,) = narrate([failed])
    assert line.text == "Input build failed for after-3: KeyError('x')"


def test_predicate_quarantined_and_invalid_emission() -> None:
    quarantined = build_frame(
        5,
        "substrate.PredicateQuarantined",
        {
            "predicate_id": "p1",
            "trigger_id": "t1",
            "reason": "slow_predicate",
            "measured_us": 9001.0,
            "k": 3,
            "error": "took 9001us",
        },
    )
    invalid = build_frame(
        6,
        "substrate.ProducerEmittedInvalidEvent",
        {
            "reason": "schema_violation",
            "raw_payload": {"n": "x"},
            "producer": _ref("writer"),
            "at_path": "$.n",
        },
    )
    quar, inval = narrate([quarantined, invalid])
    assert quar.text == "Predicate quarantined (trigger t1): slow_predicate -- took 9001us"
    assert inval.text == "writer emitted an invalid event: schema_violation at $.n"


def test_every_beat_is_a_single_line_even_with_newline_payloads() -> None:
    chunk = build_frame(
        1,
        "CodeChunk",
        {"text": "def solve(x):\n    return x\n", "chunk_index": 0},
        producer=_ref("driver"),
    )
    (line,) = narrate([chunk])
    assert "\n" not in line.text
    assert "\\n" in line.text


def test_no_beat_contains_a_raw_newline_across_a_real_record() -> None:
    rec = committed_record("multiline_payload")
    assert all("\n" not in line.text for line in narrate(rec, lifecycle=True))


def test_empty_record_narrates_to_nothing() -> None:
    assert list(narrate([])) == []
    s = narration_summary([])
    assert s.finalised is False and s.total_events == 0 and s.application_events == {}


def test_unknown_forward_compat_substrate_kind_is_named_not_dropped() -> None:
    unknown = build_frame(5, "substrate.SomethingNew", {"a": 1})
    (line,) = narrate([unknown])
    assert line.text == "SomethingNew (a=1)"


def test_degrades_on_missing_or_malformed_application_payload() -> None:
    frames = [
        build_frame(1, "CritiquePosted", None, producer=_ref("r")),
        build_frame(2, "substrate.RunFinalised", {}),
        build_frame(3, "Widget", {"x": 1}),
        build_frame(4, "Thing", "not a dict"),
    ]
    texts = [line.text for line in narrate(frames)]
    assert texts == ["r -> CritiquePosted", "Run finalised.", "? -> Widget (x=1)", "? -> Thing"]


def test_pause_beat_renders_the_resume_condition() -> None:
    paused = build_frame(
        3,
        "substrate.TerminationMatched",
        {
            "policy": "pause_await_input",
            "decision": "pause-await-input",
            "resume_condition": "human approval of the plan",
        },
    )
    (line,) = narrate([paused])
    assert line.text == "Run paused -- awaiting: human approval of the plan."


def test_pause_beat_without_condition_is_still_legible() -> None:
    paused = build_frame(
        3,
        "substrate.TerminationMatched",
        {"policy": "pause_await_input", "decision": "pause-await-input"},
    )
    (line,) = narrate([paused])
    assert line.text == "Run paused -- awaiting input."


def test_failed_finalise_reason_is_carried() -> None:
    failed = build_frame(7, "substrate.RunFinalised", {"reason": "view_failure"})
    (line,) = narrate([failed])
    assert line.text == "Run finalised (view_failure)."
    assert narration_summary([failed]).final_reason == "view_failure"


def test_summary_counts_failures_on_a_broken_run() -> None:
    started = build_frame(
        0,
        "substrate.RunStarted",
        {
            "run_id": "R1",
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
        },
    )
    failed = build_frame(1, "substrate.ProducerFailed", {"producer": _ref("a"), "error": "e"})
    finalised = build_frame(2, "substrate.RunFinalised", {})
    s = narration_summary([started, failed, finalised])
    assert s.finalised is True
    assert s.producers_failed == 1
    assert s.total_events == 3


def test_record_path_and_envelopes_give_the_same_narration_summary_and_explanation() -> None:
    from substrate.record.projections.provenance import explain_producer, trace_ancestry
    from substrate.record.read_model import Record

    rec = Record.open(REC)
    assert list(narrate(rec, lifecycle=True)) == list(narrate(REC, lifecycle=True))
    assert list(narrate(rec)) == list(narrate(list(read_record(REC))))
    assert narration_summary(rec) == narration_summary(REC)
    for instance in [
        e.payload.instance for e in rec.events() if e.kind == "substrate.TriggerFired"
    ]:
        assert explain_producer(rec, instance) == explain_producer(REC, instance)
        assert trace_ancestry(rec, instance) == trace_ancestry(REC, instance)


def test_a_path_reads_the_record_once_and_a_record_not_again(monkeypatch) -> None:
    import substrate.record.read_model as read_model
    from substrate.record.projections.provenance import trace_ancestry
    from substrate.record.read_model import Record

    reads = []
    real = read_model._read_record_raw
    monkeypatch.setattr(
        read_model, "_read_record_raw", lambda root: reads.append(root) or real(root)
    )
    instance = next(
        e.payload.instance for e in Record.open(REC).events() if e.kind == "substrate.TriggerFired"
    )
    reads.clear()
    narration_summary(REC)
    assert len(reads) == 1
    rec = Record.open(REC)
    reads.clear()
    list(narrate(rec))
    narration_summary(rec)
    trace_ancestry(rec, instance)
    assert reads == []
