# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests when an Ollama request carries a token cap, and that a truncated reply raises."""

import pytest


def test_ollama_requests_are_always_capped_and_truncation_fails_loud() -> None:
    from substrate_language_models.ollama.responder import OllamaResponder

    r = OllamaResponder("m")
    _headers, payload = r.chat_request("hi")
    assert payload["options"]["num_predict"] == payload["options"]["num_ctx"]
    assert OllamaResponder("m", max_tokens=64).chat_request("hi")[1]["options"]["num_predict"] == 64
    for cloud in ("glm-5.2:cloud", "qwen3-coder:480b-cloud"):
        assert (
            "num_predict"
            not in OllamaResponder(cloud, num_ctx=262144).chat_request("hi")[1]["options"]
        )
    assert (
        OllamaResponder("glm-5.2:cloud", max_tokens=64).chat_request("hi")[1]["options"][
            "num_predict"
        ]
        == 64
    )
    assert "num_predict" in OllamaResponder("cloud").chat_request("hi")[1]["options"]
    with pytest.raises(RuntimeError, match="token cap"):
        r._content({"done_reason": "length", "message": {"content": "partial"}})
    assert r._content({"done_reason": "stop", "message": {"content": " ok "}}) == "ok"
