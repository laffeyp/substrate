# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""

from __future__ import annotations

import asyncio
import inspect
from collections.abc import AsyncIterator
from typing import Any

import pytest

from substrate.producer.error_to_event import on_failure


def _drain(body: Any, inp: Any) -> list[Any]:
    async def go() -> list[Any]:
        return [e async for e in body(inp)]

    return asyncio.run(go())


def _emit(inp: Any, exc: Exception) -> tuple[str, Any, str]:
    return ("failed", inp, type(exc).__name__)


async def _raises_at_once(inp: Any) -> AsyncIterator[Any]:
    raise KeyError("k")
    yield  # pragma: no cover — makes this an async generator


async def _raises_after_one(inp: Any) -> AsyncIterator[Any]:
    yield "before"
    raise ValueError("late")


async def _succeeds(inp: Any) -> AsyncIterator[Any]:
    yield "a"
    yield "b"


def test_a_raise_becomes_the_emit_event_built_from_input_and_exception() -> None:
    assert _drain(on_failure(_raises_at_once, emit=_emit), {"n": 1}) == [
        ("failed", {"n": 1}, "KeyError")
    ]


def test_a_body_that_succeeds_passes_through_unchanged() -> None:
    assert _drain(on_failure(_succeeds, emit=_emit), 0) == ["a", "b"]


def test_events_yielded_before_the_raise_are_kept_then_the_emit_follows() -> None:
    assert _drain(on_failure(_raises_after_one, emit=_emit), 7) == [
        "before",
        ("failed", 7, "ValueError"),
    ]


def test_the_wrapped_body_is_still_an_async_generator_function() -> None:
    assert inspect.isasyncgenfunction(on_failure(_succeeds, emit=_emit))


def test_cancellation_is_not_swallowed() -> None:
    async def cancelled(inp: Any) -> AsyncIterator[Any]:
        raise asyncio.CancelledError
        yield  # pragma: no cover

    with pytest.raises(asyncio.CancelledError):
        _drain(on_failure(cancelled, emit=_emit), 0)
