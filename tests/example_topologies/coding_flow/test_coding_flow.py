# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the coding flow: the draft that passes wins, a failed round is mended, and it gives up."""

from example_topologies.best_of_n import Candidate, Draft, Exhausted, Solved, Verdict
from example_topologies.coding_flow import CodingFlow, CodingTask, kvstore_task
from example_topologies.coding_flow.ci_configuration import ci_responders
from substrate import Topology, read_record
from substrate.event.lifecycle import ProducerFailed
from substrate_testing.exception_repr_sites import sites_writing_a_repr
from tests.support.model_call_stubs import Raises, Remembers, Says
from example_topologies.recorded_events import recorded

TASK = kvstore_task()


def _outcome(events):
    return next((event for event in events if event["kind"] in ("Solved", "Exhausted")), None)


class MendsWhatFailed(Remembers):
    async def respond(self, request):
        self._text = TASK.ci_good if "FAILED the gate" in request.prompt else TASK.ci_bad
        return await super().respond(request)


async def test_every_draft_is_tested_and_the_one_that_passes_wins(tmp_path):
    await CodingFlow(TASK, responders=ci_responders(TASK, 3), n=3).run(tmp_path)

    verdicts = recorded(tmp_path, Verdict)
    assert len(verdicts) == 3
    assert sum(verdict.passed for verdict in verdicts) == 1
    passed = {verdict.slot: verdict.passed for verdict in verdicts}
    assert passed == {0: False, 1: False, 2: True}
    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=2)]
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"
    assert any(
        verdict.slot == outcome["payload"]["slot"] and verdict.passed for verdict in verdicts
    )


async def test_a_failed_round_is_mended_with_what_the_gate_said(tmp_path):
    writers = [MendsWhatFailed(TASK.ci_bad) for _ in range(3)]

    await CodingFlow(TASK, responders=writers, n=3, max_rounds=2).run(tmp_path)

    verdicts = recorded(tmp_path, Verdict)
    failed = [verdict for verdict in verdicts if verdict.round == 1]
    assert {verdict.slot for verdict in failed} == {0, 1, 2}
    assert all(not verdict.passed and verdict.returncode == 1 for verdict in failed)
    expected = "\n\n".join(
        f"[candidate {verdict.slot}] gate exit {verdict.returncode}\n{verdict.summary}"
        for verdict in failed
    )
    told = [draft.context for draft in recorded(tmp_path, Draft) if draft.round == 2]
    assert len(told) == 3
    for writer, failures in zip(writers, told, strict=True):
        assert failures == expected
        assert writer.requests[1].prompt == (
            f"{TASK.spec}\n\nA PRIOR attempt FAILED the gate. Return a corrected full set of files. "
            f"The gate output was:\n{failures}"
        )
    winner = next(verdict for verdict in verdicts if verdict.passed)
    assert winner.round == 2
    assert recorded(tmp_path, Solved) == [Solved(round=2, slot=winner.slot)]
    assert len(verdicts) == 6
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Solved"
    assert outcome["payload"]["round"] == 2


async def test_the_flow_gives_up_after_its_last_round(tmp_path):
    await CodingFlow(
        TASK,
        responders=[MendsWhatFailed(TASK.ci_bad) for _ in range(3)],
        n=3,
        max_rounds=1,
    ).run(tmp_path)

    assert [verdict.passed for verdict in recorded(tmp_path, Verdict)] == [False, False, False]
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=1)]
    outcome = _outcome(list(read_record(tmp_path)))
    assert outcome is not None and outcome["kind"] == "Exhausted"
    assert outcome["payload"]["rounds"] == 1


async def test_a_model_that_fails_ends_the_flow_and_no_producer_fails(tmp_path):
    await CodingFlow(TASK, responders=[Raises()], n=2, max_rounds=1).run(tmp_path)

    candidates = recorded(tmp_path, Candidate)
    assert len(candidates) == 2
    assert all("model call failed" in candidate.response for candidate in candidates)
    assert recorded(tmp_path, Exhausted) == [Exhausted(rounds=1)]
    assert recorded(tmp_path, ProducerFailed) == []


async def test_the_files_of_the_task_stand_against_a_draft_that_writes_them_too(tmp_path):
    task = CodingTask(
        name="collide",
        spec="Write f.",
        gate="grep -q fixed notes.txt",
        fixtures={"notes.txt": "fixed\n"},
        ci_good="",
        ci_bad="",
    )
    draft = "# path: notes.txt\n```\nforged\n```"

    await CodingFlow(task, responders=[Says(draft)], n=1).run(tmp_path)

    assert recorded(tmp_path, Solved) == [Solved(round=1, slot=0)]


def test_the_flow_includes_the_engine_and_starts_its_seeder():
    flow = CodingFlow(responders=[Says("files")])

    assert isinstance(flow, Topology)
    assert [producer.kind for producer in flow.producers] == [
        "seeder",
        "drafter",
        "validator",
        "judge",
    ]
    assert [trigger.id for trigger in flow.triggers] == ["draft", "validate", "judge"]
    assert [view.wire_name for view in flow.views] == ["verdicts"]
    assert [initial.producer.kind for initial in flow.initial] == ["seeder"]


def test_no_error_is_recorded_by_its_repr(repository_root):
    folder = repository_root / "example_topologies"

    assert not sites_writing_a_repr(["coding_flow/topology.py"], folder)
