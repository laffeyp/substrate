# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Kernel `Budget` primitive — Sprint 164 (initial), amended Sprint 166 (fold external F6).

Additive kernel change: `producer_kind` accepts an optional `budget: Budget` kwarg.
Sprint 164 stored the budget on the `ProducerKindReg` and exported `Budget` from
`substrate.api`. Sprint 166 amends Budget to use a named `Cap` struct for its axes
so the enforcement site reads `cap.limit` / `cap.reason` at every call site instead
of positional-tuple access that hides which slot is which.

Enforcement is a follow-on runtime sprint (roadmap v2 S1b); this test file covers
registration only.

Tests pin the additive + typed contract:
- Existing producer_kind registrations (no budget) still work; ProducerKindReg.budget is
  None by default.
- A producer_kind with a Budget stores it verbatim on the ProducerKindReg.
- A Budget can carry wall_seconds only, event_counts only, both, or neither.
- Every Cap carries a named `limit` and a named `reason` — no positional tuples.
- Budget and Cap are re-exported from substrate.api.
"""

from __future__ import annotations

from msgspec import Struct

from substrate.topology.registration import Budget, Cap
from substrate.topology.definition import Initial, Topology
from substrate.producer.definition import Producer
from substrate.topology.registration import ProducerKindReg


class _Note(Struct, frozen=True):
    text: str


async def _noop_producer(_inp):  # type: ignore[no-untyped-def]
    if False:
        yield


def _registration(budget: Budget | None = None) -> ProducerKindReg:
    noop = Producer(_noop_producer, (_Note,), budget=budget)
    topology = Topology(producers=(noop,), initial=(Initial(noop, input=None),))
    return topology.to_registration().producer_kinds[noop.kind]


def _build(*, budget: Budget | None = None) -> ProducerKindReg:
    import warnings

    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)
        return _registration(budget)


def test_producer_kind_without_budget_stores_none() -> None:
    pkr = _build()
    assert pkr.budget is None


def test_producer_kind_with_wall_seconds_budget_round_trips() -> None:
    b = Budget(wall_seconds=Cap(limit=30.0, reason="unit-test wall cap"))
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is not None
    assert pkr.budget.wall_seconds.limit == 30.0
    assert pkr.budget.wall_seconds.reason == "unit-test wall cap"
    assert pkr.budget.event_counts is None


def test_producer_kind_with_event_counts_budget_round_trips() -> None:
    b = Budget(event_counts={"ModelUsage": Cap(limit=6, reason="matched-compute cap")})
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is None
    assert pkr.budget.event_counts is not None
    cap = pkr.budget.event_counts["ModelUsage"]
    assert cap.limit == 6
    assert cap.reason == "matched-compute cap"


def test_producer_kind_with_full_budget_round_trips() -> None:
    b = Budget(
        wall_seconds=Cap(limit=600.0, reason="per-cell wall"),
        event_counts={
            "ContainerRequested": Cap(limit=1, reason="one grade container per instance"),
            "ModelUsage": Cap(limit=7, reason="n*max_rounds+localize"),
        },
    )
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is not None
    assert pkr.budget.wall_seconds.limit == 600.0
    assert pkr.budget.wall_seconds.reason == "per-cell wall"
    assert pkr.budget.event_counts is not None
    assert pkr.budget.event_counts["ContainerRequested"].limit == 1
    assert (
        pkr.budget.event_counts["ContainerRequested"].reason == "one grade container per instance"
    )
    assert pkr.budget.event_counts["ModelUsage"].limit == 7
    assert pkr.budget.event_counts["ModelUsage"].reason == "n*max_rounds+localize"


def test_empty_budget_is_legal() -> None:
    b = Budget()
    pkr = _build(budget=b)
    assert pkr.budget is b
    assert pkr.budget.wall_seconds is None
    assert pkr.budget.event_counts is None


def test_budget_frozen() -> None:
    b = Budget(wall_seconds=Cap(limit=10.0, reason="test"))
    try:
        b.wall_seconds = Cap(limit=20.0, reason="mutated")  # type: ignore[misc]
    except AttributeError as exc:
        assert "immutable type: 'Budget'" in str(exc)
    else:
        raise AssertionError("Budget should be frozen; mutation should raise AttributeError")


def test_cap_frozen() -> None:
    c = Cap(limit=10.0, reason="original")
    try:
        c.reason = "mutated"  # type: ignore[misc]
    except AttributeError as exc:
        assert "immutable type: 'Cap'" in str(exc)
    else:
        raise AssertionError("Cap should be frozen; mutation should raise AttributeError")


def test_cap_accepts_int_or_float_limit() -> None:
    wall = Cap(limit=30.0, reason="wall")
    count = Cap(limit=6, reason="count")
    assert isinstance(wall.limit, float)
    assert isinstance(count.limit, int)


def test_budget_and_cap_importable_from_kernel_topology() -> None:
    from substrate.topology.registration import Budget, Cap

    assert isinstance(Budget, type)
    assert isinstance(Cap, type)


def test_wall_seconds_budget_no_longer_warns_after_sprint_199() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _registration(Budget(wall_seconds=Cap(limit=1.0, reason="test")))
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"wall_seconds-only Budget must not warn after Sprint 199; got {budget_warnings}"
    )


def test_event_counts_budget_registers_without_a_warning() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _registration(Budget(event_counts={"_Note": Cap(limit=6, reason="test")}))
    matching = [
        w
        for w in caught
        if "event_counts" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not matching, [str(w.message) for w in matching]


def test_no_warning_when_no_budget_declared() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _registration()
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"expected no budget-related warning for a plain producer_kind; got {budget_warnings}"
    )
