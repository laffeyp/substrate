# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`on_failure`, which wraps a Producer body so that an exception becomes one declared event."""

from __future__ import annotations

import functools
from collections.abc import AsyncIterator, Callable
from typing import Any

# NOTE: Seems like an odd way to handle error handling. Couldn't all error handling files in this
# entire repo kind of look the same and be named the same thing? I'm sure there are just common
# Python conventions for that.... Here a file named failure.py is a bit of a mislead...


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
