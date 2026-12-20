# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests against a live Ollama that a prompt longer than num_ctx is cut without an error."""

from __future__ import annotations

import json
import urllib.request

import httpx
import pytest

pytestmark = pytest.mark.realmodel

_MODEL = "llama3.2:1b"
_OLLAMA_V1 = "http://localhost:11434/v1"
_OLLAMA_CHAT = "http://localhost:11434/api/chat"


def _require_model() -> None:
    try:
        ids = {m["id"] for m in httpx.get(_OLLAMA_V1 + "/models", timeout=4).json().get("data", [])}
    except Exception as exc:  # noqa: BLE001 — any unreachability is a SKIP
        pytest.skip(f"num_ctx test skipped — Ollama not reachable ({type(exc).__name__})")
    if _MODEL not in ids:
        pytest.skip(f"num_ctx test skipped — model absent: {_MODEL}")


def _chat(prompt: str, *, num_ctx: int, num_predict: int = 40) -> dict:
    payload = {
        "model": _MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        "think": False,
        "options": {"num_ctx": num_ctx, "num_predict": num_predict, "temperature": 0},
    }
    req = urllib.request.Request(
        _OLLAMA_CHAT,
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=60) as r:  # noqa: S310 — localhost only
        return json.load(r)


@pytest.mark.timeout(90)
def test_ollama_silently_truncates_when_prompt_exceeds_num_ctx() -> None:
    _require_model()
    prompt = "The quick brown fox jumps over the lazy dog. " * 200
    prompt += "\n\nFINAL_QUESTION: Reply with the single word HELLO."

    tight = _chat(prompt, num_ctx=512)
    tight_eval = tight.get("prompt_eval_count")
    tight_text = (tight.get("message") or {}).get("content", "").strip()

    assert isinstance(tight_eval, int), f"missing prompt_eval_count in tight response: {tight}"
    assert tight_eval < 512, (
        f"Ollama should truncate when prompt exceeds num_ctx=512; got "
        f"prompt_eval_count={tight_eval} (expected < 512). Either Ollama "
        f"changed behaviour or the test prompt undershot the cap."
    )
    assert "HELLO" in tight_text.upper(), (
        f"expected HELLO in the response tail (proves the FINAL_QUESTION at "
        f"the end of the prompt survived truncation); got: {tight_text!r}"
    )
    assert tight.get("done_reason") == "stop", (
        f"expected done_reason=stop (no error surfaced by Ollama despite "
        f"truncation); got {tight.get('done_reason')!r}"
    )


@pytest.mark.timeout(90)
def test_ollama_reads_whole_prompt_when_num_ctx_is_sized_up() -> None:
    _require_model()
    prompt = "The quick brown fox jumps over the lazy dog. " * 200
    prompt += "\n\nFINAL_QUESTION: Reply with the single word HELLO."

    wide = _chat(prompt, num_ctx=4096)
    wide_eval = wide.get("prompt_eval_count")
    wide_text = (wide.get("message") or {}).get("content", "").strip()

    assert isinstance(wide_eval, int), f"missing prompt_eval_count in wide response: {wide}"
    assert wide_eval >= 400, (
        f"with num_ctx=4096 Ollama should have read most of a ~2000-token "
        f"prompt; got prompt_eval_count={wide_eval}. If this is much lower "
        f"than expected, Ollama may be doing something new we need to trace."
    )
    assert "HELLO" in wide_text.upper(), f"expected HELLO in the response; got: {wide_text!r}"
