# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 396 — respond_to on the three remaining adapters, each byte-identical to its metered path.

Card 395 put `respond_to` on `DeterministicResponder` / `OllamaResponder`; card 396 completes the
seam on the wrappers (`EnsembleResponder`, `RateLimitedResponder`) and on `CliResponder`, additive
and byte-identical to each adapter's current metered behaviour. The three guards here:

  - `EnsembleResponder.respond_to` advances the SAME round-robin counter as `respond_metered` — one
    wrapped call per invocation, visiting the backends in `respond_metered`'s order — and forwards
    the chosen backend's `respond_to` result unchanged.
  - `RateLimitedResponder.respond_to` returns the inner responder's `ModelResponse` (the gate caps
    concurrency; it does not transform the answer).
  - `CliResponder.respond_to`'s `ModelResponse.usage` is byte-identical to
    `call_responder_metered(cli, prompt, system=system)` — the CLI subprocess is a real deterministic
    `python3` echo (the repo's CliResponder test double, `test_reference.py`), so no network or mock
    machinery is needed to pin the counts.
"""

from __future__ import annotations

import pytest

from substrate.adapters import (
    CliResponder,
    EnsembleResponder,
    ModelRequest,
    ModelResponse,
    ModelUsage,
    ProviderQuota,
    RateLimitedResponder,
)
from substrate.adapters.rate_limit import _reset_semaphores_for_tests
from tests.support.frozen_model_calls import call_responder_metered

_PROMPT = "summarise the three retry paths and say which one failed"
_SYSTEM = "you are a terse incident analyst; name the sequence number"

# A real, deterministic CLI double: reads the prompt from stdin (K348) and echoes it with a marker
# prefix so the reply is never empty. Mirrors tests/test_reference.py's CliResponder stand-in.
_ECHO_CMD = ["python3", "-c", "import sys; print('cli:' + sys.stdin.read().strip())"]


class _Backend:
    """A backend responder with BOTH the base `respond` seam and the metered `respond_to` seam, so an
    EnsembleResponder / RateLimitedResponder can wrap it. Records every respond_to call and tags each
    result with its own marker, so a caller can tell which backend served which call."""

    def __init__(self, marker: str) -> None:
        self.marker = marker
        self.respond_to_calls: list[ModelRequest] = []

    def respond(self, prompt: str, *, system: str = "") -> str:
        return f"{self.marker}:{prompt}"

    def respond_metered(self, prompt: str) -> tuple[str, ModelUsage]:
        return self.respond(prompt), ModelUsage(
            model=self.marker,
            prompt_tokens=1,
            completion_tokens=2,
            wall_ms=3,
            estimated=False,
        )

    async def respond_to(self, request: ModelRequest) -> ModelResponse:
        self.respond_to_calls.append(request)
        return ModelResponse(
            text=f"{self.marker}:{request.prompt}",
            usage=ModelUsage(
                model=self.marker,
                prompt_tokens=7,
                completion_tokens=8,
                wall_ms=9,
                estimated=False,
            ),
        )


async def test_ensemble_respond_to_matches_respond_metered_order_and_result() -> None:
    """respond_to visits the backends in respond_metered's round-robin order, one wrapped call each,
    and returns each chosen backend's own respond_to result unchanged."""
    markers = ["a", "b", "c"]

    # The reference order: respond_metered's usage.model names the backend it routed call i to.
    reference = EnsembleResponder([_Backend(m) for m in markers])
    metered_order = [reference.respond_metered(f"p{i}")[1].model for i in range(7)]
    assert metered_order == ["a", "b", "c", "a", "b", "c", "a"]  # round-robin from index 0

    backends = [_Backend(m) for m in markers]
    ensemble = EnsembleResponder(backends)
    results = [await ensemble.respond_to(ModelRequest(prompt=f"p{i}")) for i in range(7)]

    # Same backend order as respond_metered.
    assert [r.usage.model for r in results] == metered_order
    # Equal results: each is the chosen backend's own respond_to output, forwarded unchanged.
    for i, (result, marker) in enumerate(zip(results, metered_order, strict=True)):
        assert isinstance(result, ModelResponse)
        assert result.text == f"{marker}:p{i}"
        assert result.usage.prompt_tokens == 7 and result.usage.completion_tokens == 8
    # Exactly one wrapped call per invocation.
    assert sum(len(b.respond_to_calls) for b in backends) == 7


async def test_rate_limited_respond_to_returns_inner_result() -> None:
    """respond_to forwards through the semaphore/retry gate and returns the inner responder's own
    ModelResponse unchanged (the wrapper caps concurrency, it does not rewrite the answer)."""
    _reset_semaphores_for_tests()
    inner = _Backend("x")
    wrapped = RateLimitedResponder(
        inner, key="test:x", quota=ProviderQuota(max_concurrent_per_model=1)
    )

    out = await wrapped.respond_to(ModelRequest(prompt="hello", system="be terse"))

    assert isinstance(out, ModelResponse)
    assert out.text == "x:hello"
    assert out.usage.model == "x"
    assert out.usage.prompt_tokens == 7 and out.usage.completion_tokens == 8
    # Exactly one in-flight call made through the gate.
    assert len(inner.respond_to_calls) == 1
    assert inner.respond_to_calls[0].system == "be terse"


@pytest.mark.parametrize("system", ["", _SYSTEM], ids=["empty-system", "non-empty-system"])
async def test_cli_respond_to_usage_equals_metered_path(system: str) -> None:
    """CliResponder.respond_to is byte-identical to call_responder_metered on the same CLI: same reply
    text and a field-for-field equal stand-in ModelUsage, in both the empty-system and system cases
    (CliResponder here has no system flag, so the system text folds into the prompt via joined_prompt
    exactly as the metered path does)."""
    cli = CliResponder(_ECHO_CMD, name="echo")

    old_text, old_usage = await call_responder_metered(cli, _PROMPT, system=system)
    new = await cli.respond_to(ModelRequest(prompt=_PROMPT, system=system))

    assert isinstance(new, ModelResponse)
    assert isinstance(new.usage, ModelUsage)

    assert new.text == old_text
    assert new.usage == old_usage  # frozen Struct == is field-wise byte equality
    assert new.usage.model == old_usage.model == "CliResponder"
    assert new.usage.prompt_tokens == old_usage.prompt_tokens
    assert new.usage.completion_tokens == old_usage.completion_tokens
    assert new.usage.wall_ms == old_usage.wall_ms == 0
    assert new.usage.estimated == old_usage.estimated is True


async def test_cli_respond_to_system_folds_into_prompt() -> None:
    """A non-empty system is not inert on a flag-less CLI: it folds into the stdin prompt, so a
    system-bearing request yields a larger prompt-token count and different reply text than a bare
    one — guarding against a respond_to that silently drops request.system."""
    cli = CliResponder(_ECHO_CMD, name="echo")

    bare = await cli.respond_to(ModelRequest(prompt=_PROMPT))
    with_system = await cli.respond_to(ModelRequest(prompt=_PROMPT, system=_SYSTEM))

    assert bare.text != with_system.text
    assert with_system.usage.prompt_tokens > bare.usage.prompt_tokens
