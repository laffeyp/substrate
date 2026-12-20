# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests how OllamaResponder maps a reasoning effort to the think field of its request."""

from __future__ import annotations

import pytest

from substrate_language_models.ollama.responder import OllamaResponder
from substrate_language_models.ollama.responder import ollama_think_field


@pytest.mark.parametrize(
    ("effort", "think", "expected"),
    [
        (None, False, False),
        (None, True, True),
        ("off", False, False),
        ("off", True, False),
        ("minimal", False, "minimal"),
        ("low", True, "low"),
        ("medium", False, "medium"),
        ("high", True, "high"),
        ("xhigh", False, "xhigh"),
        ("not-a-level", False, "not-a-level"),
    ],
)
def test_think_field_mapping(effort: str | None, think: bool, expected: bool | str) -> None:
    assert ollama_think_field(effort, think) == expected
    assert type(ollama_think_field(effort, think)) is type(expected)


def test_request_sends_the_level_string() -> None:
    _, payload = OllamaResponder("m", reasoning_effort="high").chat_request("hi")
    assert payload["think"] == "high"


def test_request_sends_false_for_off() -> None:
    _, payload = OllamaResponder("m", think=True, reasoning_effort="off").chat_request("hi")
    assert payload["think"] is False


@pytest.mark.parametrize("think", [False, True])
def test_request_without_effort_sends_the_think_bool(think: bool) -> None:
    _, payload = OllamaResponder("m", think=think).chat_request("hi")
    assert payload["think"] is think


def test_default_payload_is_unchanged() -> None:
    _, payload = OllamaResponder("m", num_ctx=4096, max_tokens=64).chat_request("hi", system="s")
    assert payload == {
        "model": "m",
        "messages": [
            {"role": "system", "content": "s"},
            {"role": "user", "content": "hi"},
        ],
        "stream": False,
        "think": False,
        "options": {"num_ctx": 4096, "temperature": 0.0, "num_predict": 64},
    }


def test_thinking_property_follows_the_effort() -> None:
    assert OllamaResponder("m", reasoning_effort="low").thinking is True
    assert OllamaResponder("m", reasoning_effort="off").thinking is False
    assert OllamaResponder("m", think=True).thinking is True
    assert OllamaResponder("m", think=False).thinking is False
