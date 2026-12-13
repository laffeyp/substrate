# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 206 — session_topology refuses all_completed at build time.

`all_completed` compares started vs ended Producer counts. A pausable topology on
`all_completed` hangs on resume: the paused Producer's ProducerStarted has no
durable end across the pause, so `completed >= started` cannot hold on resume
(kernel/policies.py:90-97). The refusal must catch direct use and every depth
of composition (`any_of(all_completed(), ...)`, `any_of(any_of(all_completed()))`).
"""

from __future__ import annotations

from unittest.mock import patch

import pytest

from substrate.kernel.termination import TerminationPolicy
from substrate.kernel.registration import RegistrationError
from substrate.termination import all_completed, all_of, any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.topology import Topology
from substrate.session.topology import _refuse_all_completed, session_topology
from tests.support.session_build import session_config

pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")


def _open_scaffold() -> tuple[Topology, "TerminationPolicy | None"]:
    topo = session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            seed="hi",
            tools={},
            session_id="sess-1",
            workspace_path="/tmp/x",
        )
    )
    reg = topo.to_registration()
    return topo, reg.termination


def test_scaffold_termination_passes_refusal() -> None:
    _, termination = _open_scaffold()
    assert termination is not None
    _refuse_all_completed(termination)


def test_direct_all_completed_is_refused() -> None:
    policy = all_completed()
    with pytest.raises(RegistrationError) as info:
        _refuse_all_completed(policy)
    assert "all_completed" in str(info.value)
    assert "policies.py::all_completed" in str(info.value)


def test_all_completed_inside_any_of_is_refused() -> None:
    policy = any_of(all_completed(), threshold_count("SessionEnded", 1))
    with pytest.raises(RegistrationError):
        _refuse_all_completed(policy)


def test_all_completed_inside_nested_any_of_is_refused() -> None:
    policy = any_of(
        any_of(all_completed(), quiescence()),
        threshold_count("SessionEnded", 1),
    )
    with pytest.raises(RegistrationError):
        _refuse_all_completed(policy)


def test_all_completed_inside_all_of_is_refused() -> None:
    policy = all_of(all_completed(), threshold_count("SessionEnded", 1))
    with pytest.raises(RegistrationError):
        _refuse_all_completed(policy)


def test_session_topology_refuses_all_completed_when_wired_in_place() -> None:

    poisoned = all_completed()

    import substrate.session.topology as session_topology_mod

    with patch.object(session_topology_mod, "any_of", lambda *args: poisoned):
        with pytest.raises(RegistrationError) as info:
            session_topology(
                config=session_config(
                    driver=DeterministicResponder("x"),
                    seed="hi",
                    tools={},
                    session_id="sess-1",
                    workspace_path="/tmp/x",
                )
            )
        assert "all_completed" in str(info.value)


def test_similar_name_is_not_refused() -> None:
    from substrate.kernel.termination import Decision, TerminationPolicy

    innocuous = TerminationPolicy(
        "all_completed_kids",
        lambda ctx: Decision.CONTINUE,
    )
    _refuse_all_completed(innocuous)


def test_termination_name_lists_all_ten_triggers_and_no_all_completed() -> None:
    _, termination = _open_scaffold()
    assert termination is not None
    assert "pause_await_input" in termination.name
    assert "finalise_on(SessionEnded)" in termination.name
    assert "all_completed" not in termination.name
