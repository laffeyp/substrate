# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey

import pytest

from substrate.kernel.names import ViewName
from substrate.kernel.envelope import Subscription
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.registration import RegistrationError
from substrate.kernel.view import View
from substrate.testing import assert_event
from tests.kernel.robustness_topologies import (
    bad_final_payload_topo,
    count_three_producer,
    final_payload_topo,
    kernel_error_topo,
    no_payload_topo,
    view_failure_midcascade_topo,
    view_failure_topo,
)


# ── view-failure finalisation (technical §6.3) → status failed ─────────────────


async def test_view_failure_finalises_and_reports_failed(tmp_path):
    result = await Runtime(tmp_path / "run").run(view_failure_topo)
    assert result.status == "failed"
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised", reason="view_failure")
    assert fin["payload"]["view"] == "boom"
    assert "error" in fin["payload"]
    # RunFinalised is terminal and at-most-once even mid-cascade: exactly one, and it
    # is the LAST frame (nothing follows it).
    envs = list(read_record(tmp_path / "run"))
    finals = [i for i, e in enumerate(envs) if e["kind"] == "substrate.RunFinalised"]
    assert len(finals) == 1
    assert finals[0] == len(envs) - 1


async def test_view_failure_midcascade_appends_nothing_after_terminal(tmp_path):
    # the boom view subscribes to TriggerFired; the run finalises on the very first
    # TriggerFired (the initial). No frame may follow the terminal RunFinalised.
    result = await Runtime(tmp_path / "run").run(view_failure_midcascade_topo)
    assert result.status == "failed"
    envs = list(read_record(tmp_path / "run"))
    finals = [i for i, e in enumerate(envs) if e["kind"] == "substrate.RunFinalised"]
    assert len(finals) == 1
    assert finals[0] == len(envs) - 1
    # seq stays dense up to and including the terminal
    assert [e["seq"] for e in envs] == list(range(len(envs)))


# ── empty-View subscription rejected at registration (item 6) ──────────────────
def test_empty_view_subscription_rejected():
    class Empty:
        deterministic = True
        subscription = Subscription()

        def update(self, event):
            pass

        def value(self):
            return None

    topology = Topology(
        producers=(count_three_producer,),
        views=(View(ViewName("empty"), Empty, lambda raw: raw),),
        initial=(Initial(count_three_producer, None),),
    )
    with pytest.raises(RegistrationError, match="subscription is empty"):
        topology.to_registration()


async def test_finalisation_payload_flows_to_record_and_result(tmp_path):
    result = await Runtime(tmp_path / "run").run(final_payload_topo)
    assert result.status == "finalised"
    # surfaced on RunResult
    assert result.finalisation_payload == {"summary": "done", "ticks": 3}
    # AND recorded in the RunFinalised frame
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert fin["payload"]["finalisation_payload"] == {"summary": "done", "ticks": 3}


async def test_no_finalisation_payload_is_none_not_empty_promise(tmp_path):
    # a policy with no finalisation callback -> RunResult.finalisation_payload is None and
    # the RunFinalised frame carries no finalisation_payload key (not a dead always-None).
    result = await Runtime(tmp_path / "run").run(no_payload_topo)
    assert result.finalisation_payload is None
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert "finalisation_payload" not in fin["payload"]


async def test_non_canonical_finalisation_payload_drop_is_recorded_not_silent(tmp_path):
    # a non-canonical finalisation payload must NOT crash finalisation AND must NOT vanish
    # silently — the drop reason is recorded on the RunFinalised frame (product §1: nothing
    # consequential is silent).
    result = await Runtime(tmp_path / "run").run(bad_final_payload_topo)
    assert result.status == "finalised"
    assert result.finalisation_payload is None
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert "finalisation_payload" not in fin["payload"]
    assert "finalisation_payload_dropped" in fin["payload"]
    assert "not canonical" in fin["payload"]["finalisation_payload_dropped"]


# ── kernel error is recorded on the log, not silent (Priority B item 5) ────────--


async def test_kernel_error_is_recorded_not_silent(tmp_path):
    # an unexpected writer-internal raise must yield status=failed AND a RunFinalised
    # {reason: kernel_error} on the log — never a silently truncated record.
    result = await Runtime(tmp_path / "run").run(kernel_error_topo)
    assert result.status == "failed"
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised", reason="kernel_error")
    assert "policy exploded" in fin["payload"]["error"]
