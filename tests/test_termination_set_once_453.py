# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 453 — a termination is set once, never overwritten.

`b.termination` raises on a second run-scoped call; the CI session topology records
`threshold_count(SESSION_ENDED, 1)` through the session build (one set); a daemon-shaped session
records `pause_await_input` inside its `any_of`.
"""

from __future__ import annotations

import pytest

from substrate import api
from substrate.adapters import DeterministicResponder
from substrate.kernel.policies import TerminationPolicy
from substrate.kernel.topology import RegistrationError
from substrate.topologies.session import session_topology
from substrate.topologies.session.ci import ci_session_topology
from substrate.topologies.session.config import SessionConfig
from substrate.topologies.session.vocabulary import SESSION_ENDED
from substrate.topologies.tool_loop.tools import CALCULATOR


def _config(**over: object) -> SessionConfig:
    return SessionConfig(
        driver=DeterministicResponder(seed=0),
        driver_name="deterministic",
        driver_context_tokens=4096,
        seed="seed",
        tools=CALCULATOR,
        session_id="s_453",
        workspace_path="/tmp/s453",  # noqa: S108 — a label on the record; no files are touched
        **over,  # type: ignore[arg-type]
    )


def _members(policy: TerminationPolicy) -> list[str]:
    return [m.name for m in policy.members]


def test_second_run_scoped_termination_raises() -> None:
    b = api.TopologyBuilder()
    b.termination(api.quiescence())
    with pytest.raises(RegistrationError, match="already set"):
        b.termination(api.threshold_count("X", 1))


def test_non_run_scope_still_raises() -> None:
    with pytest.raises(RegistrationError, match="scope="):
        api.TopologyBuilder().termination(api.quiescence(), scope="producer")


def test_daemon_shaped_session_records_pause_await_input() -> None:
    policy = session_topology(_config()).termination
    assert policy is not None
    names = _members(policy)
    assert names[0].startswith("pause_await_input")
    assert names[1] == f"finalise_on({SESSION_ENDED})"


def test_config_termination_is_the_one_set() -> None:
    chosen = api.threshold_count(SESSION_ENDED, 1)
    assert session_topology(_config(termination=chosen)).termination is chosen


def test_ci_session_topology_records_session_ended_set_once() -> None:
    b = api.TopologyBuilder()
    ci_session_topology(turns=("hi", "/exit"))(b)  # a second b.termination would raise here
    reg = b.build()
    assert reg.termination is not None
    assert reg.termination.name == f"threshold_count({SESSION_ENDED},1)"
