# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a View or policy failure and a dropped finalisation payload are recorded."""

import pytest

from substrate.event import Subscription
from substrate.exceptions import RegistrationError
from substrate.record.record_reader import read_record
from substrate.runtime.execution import Runtime
from substrate.topology.definition import Initial, Topology
from substrate.view.definition import View, ViewName
from substrate.testing_support.assertions import assert_event
from tests.runtime.robustness_topologies import (
    bad_final_payload_topo,
    count_three_producer,
    final_payload_topo,
    kernel_error_topo,
    no_payload_topo,
    view_failure_midcascade_topo,
    view_failure_topo,
)


async def test_view_failure_finalises_and_reports_failed(tmp_path):
    result = await Runtime(tmp_path / "run").run(view_failure_topo)
    assert result.status == "failed"
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised", reason="view_failure")
    assert fin["payload"]["view"] == "boom"
    assert "error" in fin["payload"]
    envs = list(read_record(tmp_path / "run"))
    finals = [i for i, e in enumerate(envs) if e["kind"] == "substrate.RunFinalised"]
    assert len(finals) == 1
    assert finals[0] == len(envs) - 1


async def test_view_failure_midcascade_appends_nothing_after_terminal(tmp_path):
    result = await Runtime(tmp_path / "run").run(view_failure_midcascade_topo)
    assert result.status == "failed"
    envs = list(read_record(tmp_path / "run"))
    finals = [i for i, e in enumerate(envs) if e["kind"] == "substrate.RunFinalised"]
    assert len(finals) == 1
    assert finals[0] == len(envs) - 1
    assert [e["seq"] for e in envs] == list(range(len(envs)))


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
    assert result.finalisation_payload == {"summary": "done", "ticks": 3}
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert fin["payload"]["finalisation_payload"] == {"summary": "done", "ticks": 3}


async def test_no_finalisation_payload_is_none_not_empty_promise(tmp_path):
    result = await Runtime(tmp_path / "run").run(no_payload_topo)
    assert result.finalisation_payload is None
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert "finalisation_payload" not in fin["payload"]


async def test_non_canonical_finalisation_payload_drop_is_recorded_not_silent(tmp_path):
    result = await Runtime(tmp_path / "run").run(bad_final_payload_topo)
    assert result.status == "finalised"
    assert result.finalisation_payload is None
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised")
    assert "finalisation_payload" not in fin["payload"]
    assert "finalisation_payload_dropped" in fin["payload"]
    assert "not canonical" in fin["payload"]["finalisation_payload_dropped"]


async def test_kernel_error_is_recorded_not_silent(tmp_path):
    result = await Runtime(tmp_path / "run").run(kernel_error_topo)
    assert result.status == "failed"
    fin = assert_event(tmp_path / "run", "substrate.RunFinalised", reason="kernel_error")
    assert "policy exploded" in fin["payload"]["error"]
