# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""failure — `on_failure`, the Decorator that declares what a failed Producer body means (stage 9).

A Producer body is an async generator function: it takes the trigger's input and yields events.
Most bodies let an exception propagate, and the kernel turns it into `ProducerFailed`. A body that
must keep its round going (a drafter whose missing Candidate would leave the round one verdict short
of N) used to catch the exception inline and yield a failure-marked normal event. That choice was
buried inside the body. `on_failure(body, emit=...)` names it: the body is written to raise, and the
Decorator holds the failure path.

Built on the public body interface only (`Callable[[input], AsyncIterator[event]]`); it imports
nothing from the kernel. It catches `Exception`, never `BaseException`, so cancellation and
`GeneratorExit` pass through.
"""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable
from typing import Any

"""
NOTE: Seems like an odd way to handle error handling. Couldn't all error handling files in this entire repo kind of look the same and be named the same thing?
I'm sure there are just common Python conventions for that.... Here a file named failure.py is a bit of a mislead...
"""

def on_failure(
    body: Callable[[Any], AsyncIterator[Any]],
    *,
    emit: Callable[[Any, Exception], Any],
) -> Callable[[Any], AsyncIterator[Any]]:

    @functools.wraps(body)
    async def wrapped(inp: Any) -> AsyncIterator[Any]:
        try:
            async for event in body(inp):
                yield event
        except Exception as exc:  # noqa: BLE001 — the one declared swallow: `emit` records the failure
            yield emit(inp, exc)

    return wrapped
