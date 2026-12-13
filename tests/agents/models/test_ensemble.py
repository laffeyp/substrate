# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""EnsembleResponder — sprint 157b, pinned on the merged seam `respond_to` (stage 6, card 413).

The ensemble's four old seam methods (the sync and async, plain and metered call paths) are
removed by the contract fold; its one surviving model call is the async
`respond_to(request) -> ModelResponse`, which routes each successive call to the next backend
round-robin and forwards that backend's own `ModelResponse` UNCHANGED — "an ensemble adds routing,
not accounting". These tests exercise `respond_to` for: round-robin cycling across N backends (the
per-backend call record holds), provider-truth usage forwarded intact (`estimated=False`, the
backend's own model id), the word-count stand-in a plain backend derives in its own `respond_to`
(`estimated=True`, the backend's own id — NOT the "ensemble-standin" the removed metered path
synthesised), the degenerate single-backend case, and the empty-list rejection.
"""

from __future__ import annotations

import pytest

from substrate.agents.ensemble_responder import EnsembleResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage


class _Backend:
    def __init__(self, marker: str) -> None:
        self.marker = marker
        self.calls: list[str] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.calls.append(request.prompt)
        text = f"{self.marker}:{request.prompt}"
        return ModelResponse(
            text=text,
            usage=ModelUsage(
                model=self.marker,
                prompt_tokens=1,
                completion_tokens=2,
                wall_ms=3,
                estimated=False,
            ),
        )


class _PlainBackend:
    def __init__(self, marker: str) -> None:
        self.marker = marker
        self.calls: list[str] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.calls.append(request.prompt)
        text = f"{self.marker}:{request.prompt}"
        return ModelResponse(
            text=text,
            usage=ModelUsage(
                model=self.marker,
                prompt_tokens=len(request.prompt.split()),
                completion_tokens=len(text.split()),
                wall_ms=0,
                estimated=True,
            ),
        )


def test_empty_backing_list_is_rejected():
    with pytest.raises(ValueError, match="at least one"):
        EnsembleResponder([])


def test_len_reports_backend_count():
    ens = EnsembleResponder([_PlainBackend("a"), _PlainBackend("b")])
    assert len(ens) == 2


async def test_respond_to_cycles_round_robin_across_backends():
    a, b, c = _PlainBackend("a"), _PlainBackend("b"), _PlainBackend("c")
    ens = EnsembleResponder([a, b, c])
    outs = [(await ens.respond(ModelRequest(prompt=f"p{i}"))).text for i in range(5)]
    assert outs == ["a:p0", "b:p1", "c:p2", "a:p3", "b:p4"]
    assert a.calls == ["p0", "p3"]
    assert b.calls == ["p1", "p4"]
    assert c.calls == ["p2"]


async def test_single_backend_degenerate_case_always_that_backend():
    only = _PlainBackend("solo")
    ens = EnsembleResponder([only])
    for i in range(3):
        assert (await ens.respond(ModelRequest(prompt=f"p{i}"))).text == f"solo:p{i}"
    assert only.calls == ["p0", "p1", "p2"]


async def test_respond_to_forwards_real_metered_usage():
    a, b = _Backend("a"), _Backend("b")
    ens = EnsembleResponder([a, b])
    resp_a = await ens.respond(ModelRequest(prompt="p0"))
    resp_b = await ens.respond(ModelRequest(prompt="p1"))
    assert resp_a.text == "a:p0"
    assert resp_b.text == "b:p1"
    assert resp_a.usage.estimated is False and resp_b.usage.estimated is False
    assert resp_a.usage.model == "a" and resp_b.usage.model == "b"


async def test_respond_to_cycles_metered_usage_across_backends():
    a, b, c = _Backend("a"), _Backend("b"), _Backend("c")
    ens = EnsembleResponder([a, b, c])
    outs = []
    for i in range(6):
        resp = await ens.respond(ModelRequest(prompt=f"p{i}"))
        outs.append((resp.text, resp.usage.model))
    assert outs == [
        ("a:p0", "a"),
        ("b:p1", "b"),
        ("c:p2", "c"),
        ("a:p3", "a"),
        ("b:p4", "b"),
        ("c:p5", "c"),
    ]


async def test_respond_to_forwards_plain_backend_standin_usage():
    only = _PlainBackend("plain")
    ens = EnsembleResponder([only])
    resp = await ens.respond(ModelRequest(prompt="hello world"))
    assert resp.text == "plain:hello world"
    assert resp.usage.estimated is True
    assert resp.usage.model == "plain"
    assert resp.usage.prompt_tokens == 2
    assert resp.usage.completion_tokens == 2
