# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`on_failure`, which wraps a Producer body so that an exception becomes one declared event."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable


def on_failure[In, Out](
    body: Callable[[In], AsyncIterator[Out]],
    *,
    emit: Callable[[In, Exception], Out],
) -> Callable[[In], AsyncIterator[Out]]:

    @functools.wraps(body)
    async def wrapped(inp: In) -> AsyncIterator[Out]:
        try:
            async for event in body(inp):
                yield event
        except Exception as exc:  # noqa: BLE001 — the one declared swallow: `emit` records the failure
            yield emit(inp, exc)

    return wrapped
