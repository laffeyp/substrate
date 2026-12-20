# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a model's context length is read from Ollama, and that its absence is an error."""

import httpx
import pytest

from substrate_language_models.exceptions import ContextLengthUnknownError
from substrate_language_models.ollama.responder import OllamaResponder


def _show(monkeypatch, shown):
    asked = []

    def post(url, json, timeout):
        asked.append((url, json, timeout))
        return httpx.Response(200, json=shown, request=httpx.Request("POST", url))

    monkeypatch.setattr(httpx, "post", post)
    return asked


@pytest.mark.parametrize(
    ("key", "length"),
    [
        ("llama.context_length", 131_072),
        ("qwen2.context_length", 32_768),
        ("deepseek4.context_length", 1_048_576),
    ],
)
def test_the_context_length_is_read_for_each_model_family(monkeypatch, key, length):
    _show(monkeypatch, {"model_info": {"general.parameter_count": 1_000_000, key: length}})

    assert OllamaResponder("m").context_tokens() == length


def test_the_server_is_asked_about_the_model_by_name(monkeypatch):
    monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    asked = _show(monkeypatch, {"model_info": {"llama.context_length": 131_072}})

    OllamaResponder("llama3.2:1b").context_tokens()

    assert asked == [
        (
            "http://localhost:11434/api/show",
            {"name": "llama3.2:1b"},
            httpx.Timeout(30.0, connect=10.0),
        )
    ]


@pytest.mark.parametrize("shown", [{"model_info": {"general.parameter_count": 1_000_000}}, {}])
def test_a_model_that_reports_no_context_length_is_an_error(monkeypatch, shown):
    _show(monkeypatch, shown)

    with pytest.raises(ContextLengthUnknownError, match="mystery:1b"):
        OllamaResponder("mystery:1b").context_tokens()
