# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests where an Ollama request goes, when it carries a token cap, and what a cut reply does."""

import json

import httpx
import pytest

from substrate_language_models.exceptions import IntrospectionUnavailableError
from substrate_language_models.model_call import ModelRequest
from substrate_language_models.ollama.responder import OllamaResponder
from tests.substrate_language_models.ollama.served_ollama import serve, show


def _options(responder):
    _, payload = responder.chat_request("hi")
    return payload["options"]


@pytest.mark.parametrize(
    ("configured", "given", "address"),
    [
        (None, None, "http://localhost:11434/api/chat"),
        ("http://host.docker.internal:11434", None, "http://host.docker.internal:11434/api/chat"),
        ("http://host.docker.internal:11434", "http://other:1234", "http://other:1234/api/chat"),
    ],
)
async def test_a_request_goes_to_the_server_that_is_named(monkeypatch, configured, given, address):
    if configured is None:
        monkeypatch.delenv("OLLAMA_BASE_URL", raising=False)
    else:
        monkeypatch.setenv("OLLAMA_BASE_URL", configured)
    seen = serve(monkeypatch, lambda _: httpx.Response(200, json={"message": {"content": "hi"}}))

    await OllamaResponder("m", base_url=given).respond(ModelRequest(prompt="p"))

    assert [str(request.url) for request in seen] == [address]


def test_the_limits_given_are_sent():
    options = _options(OllamaResponder("m", num_ctx=2_097_152, num_predict=128_000))

    assert (options["num_ctx"], options["num_predict"]) == (2_097_152, 128_000)


@pytest.mark.parametrize("model", ["m", "cloud"])
def test_a_local_model_is_sent_the_window_it_reports(monkeypatch, model):
    asked = show(monkeypatch, 131_072)
    responder = OllamaResponder(model)

    first, second = _options(responder), _options(responder)

    assert first == second == {"temperature": 0.0, "num_ctx": 131_072}
    assert asked == [model]


async def test_a_request_of_a_local_model_reads_the_window(monkeypatch):
    seen = serve(monkeypatch, lambda _: httpx.Response(200, json={"message": {"content": "hi"}}))

    await OllamaResponder("m").respond(ModelRequest(prompt="p"))

    assert json.loads(seen[0].content)["options"]["num_ctx"] == 131_072


def test_a_local_model_whose_window_is_not_reported_is_an_error(monkeypatch):
    def refuse(url, json, timeout):
        raise httpx.ConnectError("connection refused")

    monkeypatch.setattr(httpx, "post", refuse)

    with pytest.raises(IntrospectionUnavailableError, match="connection refused"):
        OllamaResponder("m").chat_request("hi")


def test_a_window_that_is_given_is_not_read(monkeypatch):
    asked = show(monkeypatch, 131_072)

    options = _options(OllamaResponder("m", num_ctx=4096))

    assert (options["num_ctx"], asked) == (4096, [])


@pytest.mark.parametrize("model", ["glm-5.2:cloud", "qwen3-coder:480b-cloud"])
def test_a_cloud_model_is_sent_no_window(monkeypatch, model):
    asked = show(monkeypatch, 131_072)

    assert _options(OllamaResponder(model)) == {"temperature": 0.0}
    assert asked == []


@pytest.mark.parametrize("model", ["glm-5.2:cloud", "qwen3-coder:480b-cloud"])
def test_a_cloud_model_gets_no_cap_unless_one_is_given(model):
    assert "num_predict" not in _options(OllamaResponder(model, num_ctx=262_144))


@pytest.mark.parametrize("model", ["m", "glm-5.2:cloud"])
def test_a_cap_that_is_given_is_sent(model):
    assert _options(OllamaResponder(model, num_ctx=4096, max_tokens=64))["num_predict"] == 64


def test_a_reply_cut_at_the_cap_is_an_error():
    with pytest.raises(RuntimeError, match="token cap"):
        OllamaResponder("m", num_predict=64).streamed_reply("partial", {"done_reason": "length"})


def test_the_space_around_a_reply_is_taken_off():
    reply = OllamaResponder("m").streamed_reply(" ok ", {"done_reason": "stop"})

    assert reply.text == "ok"
