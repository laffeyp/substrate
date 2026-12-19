# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a Budget and its Caps reach the Topology's Producer unchanged and are frozen."""

from __future__ import annotations

from typing import Any

from msgspec import Struct

from substrate.producer.producer import Budget, Cap, Producer
from substrate.topology.topology import Initial, Topology


class _Note(Struct, frozen=True):
    text: str


async def _noop_producer(_inp):  # type: ignore[no-untyped-def]
    if False:
        yield


def _validated_producer(budget: Budget | None = None) -> Producer[Any, Any]:
    noop = Producer(_noop_producer, (_Note,), budget=budget)
    topology = Topology(producers=(noop,), initial=(Initial(noop, input=None),))
    topology.validate()
    (producer,) = topology.producers
    return producer


def test_producer_kind_without_budget_stores_none() -> None:
    assert _validated_producer().budget is None


def test_producer_kind_with_wall_seconds_budget_round_trips() -> None:
    b = Budget(wall_seconds=Cap(limit=30.0, reason="unit-test wall cap"))
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is not None
    assert budget.wall_seconds.limit == 30.0
    assert budget.wall_seconds.reason == "unit-test wall cap"
    assert budget.event_counts is None


def test_producer_kind_with_event_counts_budget_round_trips() -> None:
    b = Budget(event_counts={"ModelUsage": Cap(limit=6, reason="matched-compute cap")})
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is None
    assert budget.event_counts is not None
    cap = budget.event_counts["ModelUsage"]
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
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is not None
    assert budget.wall_seconds.limit == 600.0
    assert budget.wall_seconds.reason == "per-cell wall"
    assert budget.event_counts is not None
    assert budget.event_counts["ContainerRequested"].limit == 1
    assert budget.event_counts["ContainerRequested"].reason == "one grade container per instance"
    assert budget.event_counts["ModelUsage"].limit == 7
    assert budget.event_counts["ModelUsage"].reason == "n*max_rounds+localize"


def test_empty_budget_is_legal() -> None:
    b = Budget()
    budget = _validated_producer(b).budget
    assert budget is b
    assert budget.wall_seconds is None
    assert budget.event_counts is None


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
    from substrate.topology import Budget, Cap

    assert isinstance(Budget, type)
    assert isinstance(Cap, type)


def test_wall_seconds_budget_no_longer_warns_after_sprint_199() -> None:
    import warnings

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        _validated_producer(Budget(wall_seconds=Cap(limit=1.0, reason="test")))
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
        _validated_producer(Budget(event_counts={"_Note": Cap(limit=6, reason="test")}))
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
        _validated_producer()
    budget_warnings = [
        w for w in caught if "Budget" in str(w.message) and issubclass(w.category, UserWarning)
    ]
    assert not budget_warnings, (
        f"expected no budget-related warning for a plain producer_kind; got {budget_warnings}"
    )
