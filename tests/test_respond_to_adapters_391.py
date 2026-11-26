# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Card 391 byte-identity guard — respond_to on the three remaining adapters (refactor stage 6).

Card 390 added `respond_to` to DeterministicResponder and OllamaResponder; card 391 completes the
seam additively on EnsembleResponder, RateLimitedResponder and CliResponder, each byte-identical to
its current metered path. The three things that must hold before cards 392-393 remove the old path:

  - `EnsembleResponder.respond_to` round-robins over the wrapped responders in the SAME order
    `respond_metered` does (one wrapped call per invocation, counter from 0) and returns each wrapped
    responder's own result.
  - `RateLimitedResponder.respond_to` returns the inner adapter's `ModelResponse` unchanged, through
    one pass of the semaphore/retry gate.
  - `CliResponder.respond_to` derives the SAME `ModelUsage` as its current metered path
    (`call_responder_metered`), for a CLI with and without a native system channel, system empty and
    non-empty.
"""

from __future__ import annotations

import asyncio
from typing import Any, Coroutine, TypeVar

import pytest

from substrate.adapters import (
    CliResponder,
    EnsembleResponder,
    ModelRequest,
    ModelResponse,
)
from substrate.adapters.models import ModelUsage, call_responder_metered
from substrate.adapters.rate_limit import (
    OllamaQuota,
    RateLimitedResponder,
    _reset_semaphores_for_tests,
)

T = TypeVar("T")


def _run(coro: Coroutine[Any, Any, T]) -> T:
    return asyncio.run(coro)


# ── EnsembleResponder ───────────────────────────────────────────────────────────


class _EnsembleStub:
    """A backend whose `respond_metered` and `respond_to` return the same marked text + usage, so a
    caller can tell which backend served each call and compare the two paths call-for-call."""

    def __init__(self, marker: str) -> None:
        self.marker = marker

    def _usage(self) -> ModelUsage:
        return ModelUsage(
            model=self.marker,
            prompt_tokens=1,
            completion_tokens=2,
            wall_ms=3,
            estimated=False,  # provider-truth marker — the ensemble must preserve it, not synthesise
        )

    def respond(self, prompt: str) -> str:
        return f"{self.marker}:{prompt}"

    def respond_metered(self, prompt: str) -> tuple[str, ModelUsage]:
        return f"{self.marker}:{prompt}", self._usage()

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        return ModelResponse(text=f"{self.marker}:{request.prompt}", usage=self._usage())


def test_ensemble_respond_to_matches_respond_metered_order_and_result() -> None:
    prompts = [f"p{i}" for i in range(5)]

    metered_ens = EnsembleResponder([_EnsembleStub("a"), _EnsembleStub("b"), _EnsembleStub("c")])
    metered = [metered_ens.respond_metered(p) for p in prompts]

    respond_to_ens = EnsembleResponder([_EnsembleStub("a"), _EnsembleStub("b"), _EnsembleStub("c")])
    responses = [_run(respond_to_ens.respond_to(ModelRequest(prompt=p))) for p in prompts]

    # Same backend served the same call index (round-robin a, b, c, a, b from counter 0) — so the
    # marker in the text matches position for position, proving identical visiting order.
    assert [text for text, _ in metered] == [r.text for r in responses]
    assert [usage for _, usage in metered] == [r.usage for r in responses]
    assert [r.text for r in responses] == ["a:p0", "b:p1", "c:p2", "a:p3", "b:p4"]


# ── RateLimitedResponder ────────────────────────────────────────────────────────


class _InnerRespondTo:
    """An inner Responder whose respond_to returns a fixed ModelResponse and records each call, so a
    test can prove the wrapper passes the inner's result through one gate pass unchanged."""

    def __init__(self) -> None:
        self.seen: list[ModelRequest] = []

    def respond(self, prompt: str) -> str:  # pragma: no cover — sync path unused here
        return "sync-unused"

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        self.seen.append(request)
        return ModelResponse(
            text=f"inner:{request.prompt}",
            usage=ModelUsage(
                model="inner", prompt_tokens=5, completion_tokens=6, wall_ms=7, estimated=False
            ),
        )


@pytest.fixture(autouse=True)
def _clean_semaphores() -> Any:
    _reset_semaphores_for_tests()
    yield
    _reset_semaphores_for_tests()


def test_rate_limited_respond_to_returns_inner_result() -> None:
    inner = _InnerRespondTo()
    wrapper = RateLimitedResponder(inner, key="test:rl", quota=OllamaQuota.local())

    resp = _run(wrapper.respond_to(ModelRequest(prompt="hello")))

    assert resp.text == "inner:hello"
    assert resp.usage == ModelUsage(
        model="inner", prompt_tokens=5, completion_tokens=6, wall_ms=7, estimated=False
    )
    assert len(inner.seen) == 1  # one gate pass, no retry on a healthy call


# ── CliResponder ─────────────────────────────────────────────────────────────────


def _fake_cli_reply() -> Any:
    async def _arespond(prompt: str, *, system: str = "") -> str:
        return f"reply::{prompt}::{system}"

    return _arespond


def test_cli_respond_to_usage_matches_metered_no_system_channel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cli = CliResponder(["echo"], name="echo")  # no system_flag => no native system channel
    monkeypatch.setattr(cli, "arespond", _fake_cli_reply())
    prompt = "count the words that make up this particular cli prompt"

    # empty system: the old path folds nothing; respond_to must match it byte for byte
    old_text, old_usage = _run(call_responder_metered(cli, prompt))
    resp = _run(cli.respond_to(ModelRequest(prompt=prompt)))
    assert resp.text == old_text
    assert resp.usage == old_usage
    assert resp.usage.estimated is True
    assert resp.usage.wall_ms == 0
    assert resp.usage.model == "CliResponder"

    # non-empty system with NO native channel: the old path folds system into the prompt
    system = "be a terse selector"
    old_text_s, old_usage_s = _run(call_responder_metered(cli, prompt, system=system))
    resp_s = _run(cli.respond_to(ModelRequest(prompt=prompt, system=system)))
    assert resp_s.text == old_text_s
    assert resp_s.usage == old_usage_s


def test_cli_respond_to_usage_matches_metered_with_system_channel(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    cli = CliResponder(["echo"], name="echo", system_flag=["--system-prompt"])  # native channel
    monkeypatch.setattr(cli, "arespond", _fake_cli_reply())
    prompt = "pick one option from the menu for the incoming request"
    system = "you are a terse selector that answers from the menu"

    old_text, old_usage = _run(call_responder_metered(cli, prompt, system=system))
    resp = _run(cli.respond_to(ModelRequest(prompt=prompt, system=system)))

    # system rides natively, but prompt_tokens still counts the folded joined_prompt, matching
    # call_responder_metered's derived-usage rule exactly.
    assert resp.text == old_text
    assert resp.usage == old_usage
    assert resp.usage.estimated is True
    assert resp.usage.wall_ms == 0
