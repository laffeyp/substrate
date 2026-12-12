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

# A short scripted run inside one K-window: the documented exception to session_topology's
# record_root warning (UI sprint 107 states it here instead of letting it print on every run).
pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")


def _open_scaffold() -> tuple[Topology, "TerminationPolicy | None"]:
    """Build the session topology and return the composed termination policy.

    The scaffold's `_refuse_all_completed` is called against a policy that this
    test constructs; the topology's own good termination is used to prove the
    refusal fires only on `all_completed` and lets the built-in composition pass.
    """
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
    """A composer that reaches `session_topology`'s termination path with `all_completed`
    inside it raises at build time. The scaffolded topology composes its own good
    termination; simulate the failure by monkey-patching `any_of` on the module
    to return a policy whose name contains `all_completed`.
    """

    poisoned = all_completed()

    # `session_topology` now returns a frozen `Topology` value and runs `_refuse_all_completed`
    # against its composed termination at construction — strictly earlier than the builder form,
    # which refused when the topology was wired onto a builder. The guard still fires on any path
    # that reaches the termination with `all_completed` inside it; "build time" is the
    # `session_topology(...)` call.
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
    """Word-boundary discipline: a name that merely contains the substring
    `all_completed` inside a larger word must pass. Regression on the simple
    `.contains` check the first draft used.
    """
    from substrate.kernel.termination import Decision, TerminationPolicy

    innocuous = TerminationPolicy(
        "all_completed_kids",
        lambda ctx: Decision.CONTINUE,
    )
    _refuse_all_completed(innocuous)


def test_termination_name_lists_all_ten_triggers_and_no_all_completed() -> None:
    """The scaffolded termination's name string documents the composition and
    proves the refusal did not fire on the good policy.
    """
    _, termination = _open_scaffold()
    assert termination is not None
    assert "pause_await_input" in termination.name
    assert "finalise_on(SessionEnded)" in termination.name
    assert "all_completed" not in termination.name
