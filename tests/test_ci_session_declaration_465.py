# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 465 — `ci_session_topology` returns a `Topology`, and `to_registration()` on it equals
the `Registration` the old builder-function path built.

`_old_ci_session` below is the pre-465 builder function, kept as the oracle: it translates the
session `Topology` onto a builder, then adds the `driver_stepper` kind, its initial and the
`driver-stepper-on-returned` Trigger through builder calls.
"""

from __future__ import annotations

from typing import Any

from substrate import api
from substrate.adapters import DeterministicResponder
from substrate.declaration import Topology
from substrate.kernel.topology import Registration
from substrate.topologies.session import UserMessage, session_topology
from substrate.topologies.session.config import SessionConfig
from substrate.topologies.tool_loop.tools import CALCULATOR
from substrate.topologies.session.ci import _ci_stepper_factory, ci_session_topology
from substrate.topologies.session.vocabulary import (
    PRODUCER_KIND_DRIVER_STEPPER,
    TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED,
    TURN_END_KINDS,
)

_TURNS = ("what is 2+2", "and 3+3", "/exit")


def _old_ci_session(turns: tuple[str, ...]) -> Registration:
    cfg = SessionConfig(
        driver=DeterministicResponder(seed=0),
        driver_name="deterministic",
        driver_context_tokens=4096,
        seed="you are a companion in a terminal session",
        tools=CALCULATOR,
        per_turn="",
        max_turns=200,
        turn_max_steps=8,
        session_id="s_CI_old",
        workspace_path="/tmp/session-ci",  # noqa: S108 — a label on the record
        script=None,
        termination=api.threshold_count("SessionEnded", 1),
    )
    base = session_topology(config=cfg)
    b = api.TopologyBuilder()
    base(b)
    b.producer_kind(
        PRODUCER_KIND_DRIVER_STEPPER,
        schemas=[UserMessage],
        schema_version=1,
        factory=lambda: _ci_stepper_factory(turns),
        deterministic=True,
    )
    b.initial(PRODUCER_KIND_DRIVER_STEPPER, input={"turn_index": 0})
    b.trigger(
        TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED,
        subscription=api.Subscription(kinds=TURN_END_KINDS),
        predicate=lambda ctx: int(ctx.event.payload.get("turn_index", 0)) + 1 < len(turns),
        starts=PRODUCER_KIND_DRIVER_STEPPER,
        input_builder=lambda ctx: {"turn_index": int(ctx.event.payload.get("turn_index", 0)) + 1},
        policy=api.PerEvent(),
    )
    return b.build()


def test_ci_session_topology_is_a_declaration() -> None:
    topo = ci_session_topology(turns=_TURNS)
    assert isinstance(topo, Topology)
    assert hasattr(topo, "to_registration")


def test_driver_stepper_pieces_are_declared() -> None:
    reg = ci_session_topology(turns=_TURNS).to_registration()
    stepper = reg.producer_kinds[PRODUCER_KIND_DRIVER_STEPPER]
    assert stepper.deterministic is True
    assert set(stepper.schemas) == {"UserMessage"}
    assert [(i.kind, i.input) for i in reg.initials] == [
        ("session_prompt", {}),
        (PRODUCER_KIND_DRIVER_STEPPER, {"turn_index": 0}),
    ]
    (trigger,) = [t for t in reg.triggers if t.id == TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED]
    assert trigger.subscription.kinds == TURN_END_KINDS
    assert trigger.starts == PRODUCER_KIND_DRIVER_STEPPER
    assert isinstance(trigger.policy, api.PerEvent)
    assert reg.termination is not None
    assert reg.termination.name == "threshold_count(SessionEnded,1)"


def test_registration_equals_the_builder_function_path() -> None:
    new = ci_session_topology(turns=_TURNS, session_id="s_CI_old").to_registration()
    old = _old_ci_session(_TURNS)
    assert list(new.producer_kinds) == list(old.producer_kinds)
    assert [t.id for t in new.triggers] == [t.id for t in old.triggers]
    assert new.initials == old.initials
    assert new.termination is not None and old.termination is not None
    assert new.termination.name == old.termination.name


def _fire(reg: Registration, kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    (t,) = [t for t in reg.triggers if t.id == TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED]
    ev = type("E", (), {"kind": kind, "payload": payload, "seq": 1, "producer": None})()
    ctx = type("C", (), {"event": ev, "views": {}, "staged": {}})()
    return t.predicate(ctx), (t.input_builder(ctx) if t.predicate(ctx) else None)  # type: ignore[arg-type]


def test_returned_trigger_behaves_as_the_raw_form_on_returned_and_park() -> None:
    new = ci_session_topology(turns=_TURNS).to_registration()
    old = _old_ci_session(_TURNS)
    for kind, payload in (
        ("Returned", {"turn_index": 0, "reason": "replied", "detail": ""}),
        ("Returned", {"turn_index": 1, "reason": "replied", "detail": ""}),
        ("Returned", {"turn_index": 2, "reason": "replied", "detail": ""}),
        ("Park", {"awaiting": "user", "turn_index": 0, "reason": "final_answer", "detail": ""}),
        ("Park", {"awaiting": "user", "turn_index": 2, "reason": "final_answer", "detail": ""}),
    ):
        assert _fire(new, kind, payload) == _fire(old, kind, payload), (kind, payload)
    assert _fire(new, "Returned", {"turn_index": 0, "reason": "r"}) == (True, {"turn_index": 1})
    assert _fire(new, "Returned", {"turn_index": 2, "reason": "r"}) == (False, None)
