# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 465 — `ci_session_topology` returns a `Topology` whose registration declares the
driver stepper, its initial and the `driver-stepper-on-returned` Trigger.
"""

from __future__ import annotations

from typing import Any

from substrate.kernel.trigger import PerEvent
from substrate.kernel.topology import Topology
from substrate.kernel.registration import Registration
from tests.support.ci_session import calculator_ci_session
from substrate.session.vocabulary import (
    TURN_END_KINDS,
    SessionProducerKind,
    SessionTriggerId,
)

_TURNS = ("what is 2+2", "and 3+3", "/exit")


def test_ci_session_topology_is_a_declaration() -> None:
    topo = calculator_ci_session(turns=_TURNS)
    assert isinstance(topo, Topology)
    assert hasattr(topo, "to_registration")


def test_driver_stepper_pieces_are_declared() -> None:
    reg = calculator_ci_session(turns=_TURNS).to_registration()
    stepper = reg.producer_kinds[SessionProducerKind.DRIVER_STEPPER]
    assert stepper.deterministic is True
    assert set(stepper.schemas) == {"UserMessage"}
    assert [(i.kind, i.input) for i in reg.initials] == [
        ("session_prompt", {}),
        (SessionProducerKind.DRIVER_STEPPER, {"turn_index": 0}),
    ]
    (trigger,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    assert trigger.subscription.kinds == TURN_END_KINDS
    assert trigger.starts == SessionProducerKind.DRIVER_STEPPER
    assert isinstance(trigger.policy, PerEvent)
    assert reg.termination is not None
    assert reg.termination.name == "threshold_count(SessionEnded,1)"


def _fire(reg: Registration, kind: str, payload: dict[str, Any]) -> tuple[bool, Any]:
    (t,) = [t for t in reg.triggers if t.id == SessionTriggerId.DRIVER_STEPPER_ON_RETURNED]
    ev = type("E", (), {"kind": kind, "payload": payload, "seq": 1, "producer": None})()
    ctx = type("C", (), {"event": ev, "views": {}, "staged": {}})()
    return t.predicate(ctx), (t.input_builder(ctx) if t.predicate(ctx) else None)  # type: ignore[arg-type]


def test_returned_trigger_behaves_as_the_raw_form_on_returned_and_park() -> None:
    reg = calculator_ci_session(turns=_TURNS).to_registration()
    # the raw form: fire while turn_index + 1 < len(turns), starting turn_index + 1
    cases: tuple[tuple[str, dict[str, Any], tuple[bool, Any]], ...] = (
        (
            "Returned",
            {"turn_index": 0, "reason": "replied", "detail": ""},
            (True, {"turn_index": 1}),
        ),
        (
            "Returned",
            {"turn_index": 1, "reason": "replied", "detail": ""},
            (True, {"turn_index": 2}),
        ),
        ("Returned", {"turn_index": 2, "reason": "replied", "detail": ""}, (False, None)),
        (
            "Park",
            {"awaiting": "user", "turn_index": 0, "reason": "final_answer", "detail": ""},
            (True, {"turn_index": 1}),
        ),
        (
            "Park",
            {"awaiting": "user", "turn_index": 2, "reason": "final_answer", "detail": ""},
            (False, None),
        ),
    )
    for kind, payload, expected in cases:
        assert _fire(reg, kind, payload) == expected, (kind, payload)
    assert _fire(reg, "Returned", {"turn_index": 0, "reason": "r"}) == (True, {"turn_index": 1})
    assert _fire(reg, "Returned", {"turn_index": 2, "reason": "r"}) == (False, None)
