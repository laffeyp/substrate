# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 388 — a declaration.Producer with ``state=`` keeps state across firings within a run,
fresh per run.

``Producer.state`` is documented as "a factory called once per run for a body that keeps state
across firings (``prev_write`` in tool_loop)". The body a ``state=`` Producer registers must be
the SAME object across the Producer's firings within one run (so the body's closed-over state
is shared — the anti-spin guard works), and a FRESH object on the next run (no leak between
runs). Card 365's ``Topology.__call__`` built a factory that called the state factory on every
invocation, so the kernel (which calls the registered factory once per instance / per firing)
got a fresh body each firing — the shared state was dead. tool_loop is the first ``state=`` user.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from typing import Any

import msgspec

from substrate import api
from substrate import declaration as decl


class _Tick(msgspec.Struct, frozen=True):
    n: int


def _stateful_body_factory() -> decl.Body[Any, _Tick]:
    """A fresh body closing over its own counter; each call makes a new counter."""
    seen: list[int] = []

    async def body(_input: Any) -> AsyncIterator[_Tick]:
        seen.append(len(seen))
        yield _Tick(n=len(seen))

    # tag the closed-over state so the test can read which body it is
    body._seen = seen  # type: ignore[attr-defined]
    return body


def _registered_tick_factory() -> Any:
    """Translate a one-Producer Topology onto a real builder and return the registered factory
    for the stateful producer (a fresh translation each call — i.e. a fresh run)."""
    p = decl.Producer(body=_stateful_body_factory(), emits=(_Tick,), state=_stateful_body_factory)
    topo = decl.Topology(producers=(p,), initial=(decl.Initial(p, None),))
    b = api.TopologyBuilder()
    topo(b)
    reg = b.build()
    kinds = reg.producer_kinds  # type: ignore[attr-defined]
    (only,) = [v for v in kinds.values()] if isinstance(kinds, dict) else [kinds[0]]
    return only.factory


def test_state_body_is_shared_across_firings_within_one_run() -> None:
    factory = _registered_tick_factory()
    # the kernel calls factory() once per instance / per firing; within one run (one
    # translation) every firing must get the SAME body, so the closed-over state is shared.
    first = factory()
    second = factory()
    assert first is second, "state= body must be shared across firings within a run"


def test_state_body_is_fresh_across_runs() -> None:
    # a second translation is a second run; it must get a different body (no state leak).
    first_run = _registered_tick_factory()()
    second_run = _registered_tick_factory()()
    assert first_run is not second_run, "state= body must be fresh per run"
