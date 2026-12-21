# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that `on_failure` turns a raise in a Producer body into the event its `emit` builds."""

import asyncio
import inspect

import pytest

from substrate.producer.error_to_event import on_failure


def _describe(given, error):
    return ("failed", given, type(error).__name__)


async def _raise_at_once(_given):
    raise KeyError("k")
    yield


async def _raise_after_one(_given):
    yield "before"
    raise ValueError("late")


async def _succeed(_given):
    yield "a"
    yield "b"


async def _be_cancelled(_given):
    raise asyncio.CancelledError
    yield


async def _events(body, given):
    return [event async for event in on_failure(body, emit=_describe)(given)]


async def test_a_raise_becomes_the_event_built_from_the_input_and_the_error():
    assert await _events(_raise_at_once, {"n": 1}) == [("failed", {"n": 1}, "KeyError")]


async def test_a_body_that_succeeds_passes_through_unchanged():
    assert await _events(_succeed, 0) == ["a", "b"]


async def test_events_given_before_the_raise_are_kept_and_the_failure_follows():
    assert await _events(_raise_after_one, 7) == ["before", ("failed", 7, "ValueError")]


def test_the_wrapped_body_is_still_an_async_generator_function():
    assert inspect.isasyncgenfunction(on_failure(_succeed, emit=_describe))


async def test_a_cancellation_is_passed_on():
    with pytest.raises(asyncio.CancelledError):
        await _events(_be_cancelled, 0)
