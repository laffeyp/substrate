# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The one `respond(request)` seam on the wrappers and CommandLineResponder,
each byte-identical to the frozen metered path (stage 6, the fold — formerly the card-396
`respond_to` oracle). The guards:

  - `EnsembleResponder.respond` cycles the backends round-robin — one wrapped call per invocation —
    and forwards the chosen backend's `respond` result unchanged.
  - `RateLimitedResponder.respond` returns the inner responder's `ModelResponse` (the gate caps
    concurrency; it does not transform the answer).
  - `CommandLineResponder.respond`'s `ModelResponse.usage` is byte-identical to the frozen
    `call_responder_metered(cli, prompt, system=system)` reference — the CLI subprocess is a real
    deterministic `python3` echo, so no network or mock machinery is needed to pin the counts.
"""

from __future__ import annotations

import pytest

from substrate.agents.command_line.responder import CommandLineResponder
from substrate.agents.ensemble_responder import EnsembleResponder
from substrate.agents.rate_limit import ProviderQuota, RateLimitedResponder
from substrate.agents.model_call import ModelRequest, ModelResponse, ModelUsage
from substrate.agents.rate_limit import SemaphorePool
from tests.support.frozen_model_calls import call_responder_metered

_PROMPT = "summarise the three retry paths and say which one failed"
_SYSTEM = "you are a terse incident analyst; name the sequence number"

# A real, deterministic CLI double: reads the prompt from stdin (K348) and echoes it with a marker
# prefix so the reply is never empty.
# Mirrors tests/agents/models/test_command_line_and_ollama_responders.py's CommandLineResponder
# stand-in.
_ECHO_CMD = ["python3", "-c", "import sys; print('cli:' + sys.stdin.read().strip())"]


class _Backend:
    """A backend responder with the one `respond(request)` seam, so an EnsembleResponder /
    RateLimitedResponder can wrap it. Records every call and tags each result with its own marker,
    so a caller can tell which backend served which call."""

    def __init__(self, marker: str) -> None:
        self.marker = marker
        self.calls: list[ModelRequest] = []

    async def respond(self, request: ModelRequest) -> ModelResponse:
        self.calls.append(request)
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


async def test_ensemble_respond_cycles_round_robin_and_forwards_result() -> None:
    """respond cycles the backends round-robin, one wrapped call each, and returns each chosen
    backend's own respond result unchanged."""
    markers = ["a", "b", "c"]
    backends = [_Backend(m) for m in markers]
    ensemble = EnsembleResponder(backends)
    results = [await ensemble.respond(ModelRequest(prompt=f"p{i}")) for i in range(7)]

    expected_order = ["a", "b", "c", "a", "b", "c", "a"]  # round-robin from index 0
    assert [r.usage.model for r in results] == expected_order
    # Each result is the chosen backend's own respond output, forwarded unchanged.
    for i, (result, marker) in enumerate(zip(results, expected_order, strict=True)):
        assert isinstance(result, ModelResponse)
        assert result.text == f"{marker}:p{i}"
        assert result.usage.prompt_tokens == 7 and result.usage.completion_tokens == 8
    # Exactly one wrapped call per invocation.
    assert sum(len(b.calls) for b in backends) == 7


async def test_rate_limited_respond_returns_inner_result() -> None:
    """respond forwards through the semaphore/retry gate and returns the inner responder's own
    ModelResponse unchanged (the wrapper caps concurrency, it does not rewrite the answer)."""
    inner = _Backend("x")
    wrapped = RateLimitedResponder(
        inner, key="test:x", quota=ProviderQuota(max_concurrent_per_model=1), gates=SemaphorePool()
    )

    out = await wrapped.respond(ModelRequest(prompt="hello", system="be terse"))

    assert isinstance(out, ModelResponse)
    assert out.text == "x:hello"
    assert out.usage.model == "x"
    assert out.usage.prompt_tokens == 7 and out.usage.completion_tokens == 8
    # Exactly one in-flight call made through the gate.
    assert len(inner.calls) == 1
    assert inner.calls[0].system == "be terse"


@pytest.mark.parametrize("system", ["", _SYSTEM], ids=["empty-system", "non-empty-system"])
async def test_cli_respond_usage_equals_metered_path(system: str) -> None:
    """CommandLineResponder.respond is byte-identical to call_responder_metered on the same CLI:
    same reply text and a field-for-field equal stand-in ModelUsage, in both the empty-system and
    system cases (CommandLineResponder here has no system flag, so the system text folds into the
    prompt via joined_prompt
    exactly as the metered path does)."""
    cli = CommandLineResponder(_ECHO_CMD, name="echo")

    old_text, old_usage = await call_responder_metered(cli, _PROMPT, system=system)
    new = await cli.respond(ModelRequest(prompt=_PROMPT, system=system))

    assert isinstance(new, ModelResponse)
    assert isinstance(new.usage, ModelUsage)

    assert new.text == old_text
    assert new.usage == old_usage  # frozen Struct == is field-wise byte equality
    assert new.usage.model == old_usage.model == "CommandLineResponder"
    assert new.usage.prompt_tokens == old_usage.prompt_tokens
    assert new.usage.completion_tokens == old_usage.completion_tokens
    assert new.usage.wall_ms == old_usage.wall_ms == 0
    assert new.usage.estimated == old_usage.estimated is True


async def test_cli_respond_system_folds_into_prompt() -> None:
    """A non-empty system is not inert on a flag-less CLI: it folds into the stdin prompt, so a
    system-bearing request yields a larger prompt-token count and different reply text than a bare
    one — guarding against a respond that silently drops request.system."""
    cli = CommandLineResponder(_ECHO_CMD, name="echo")

    bare = await cli.respond(ModelRequest(prompt=_PROMPT))
    with_system = await cli.respond(ModelRequest(prompt=_PROMPT, system=_SYSTEM))

    assert bare.text != with_system.text
    assert with_system.usage.prompt_tokens > bare.usage.prompt_tokens
