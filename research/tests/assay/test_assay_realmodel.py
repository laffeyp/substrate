# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live Ollama model's token and latency counts reach its reply and the report."""

from __future__ import annotations

import httpx
import pytest
from msgspec import Struct

from research.assay import (
    BASELINE,
    PASS,
    Arm,
    Case,
    LogProjectionOracle,
    Suite,
    build_report,
    run_suite,
)
from substrate import Initial, Producer, Topology, all_completed
from substrate_language_models.model_call import ModelRequest, ModelUsage
from substrate_language_models.ollama.responder import OllamaResponder

pytestmark = pytest.mark.realmodel

_OLLAMA_V1 = "http://localhost:11434/v1"
_MODEL = "qwen2.5:7b-instruct"


@pytest.fixture
def model() -> str:
    try:
        served = httpx.get(_OLLAMA_V1 + "/models", timeout=4).json()
    except (httpx.HTTPError, ValueError) as error:
        pytest.skip(f"real-model assay skipped — Ollama not reachable ({type(error).__name__})")
    if _MODEL not in {entry["id"] for entry in served.get("data") or []}:
        pytest.skip(f"real-model assay skipped — model(s) absent: {_MODEL}")
    return _MODEL


@pytest.mark.timeout(120)
async def test_metered_seam_captures_real_provider_accounting(model):
    responder = OllamaResponder(model, max_tokens=64)

    reply = await responder.respond(
        ModelRequest(prompt="In one short sentence, what is an append-only log?")
    )

    usage = reply.usage
    assert usage.estimated is False, (
        f"metered seam did not mark live usage as provider truth: {usage}"
    )
    assert usage.prompt_tokens > 0, f"no real prompt tokens from the provider: {usage}"
    assert usage.completion_tokens > 0, f"no real completion tokens from the provider: {usage}"
    assert usage.wall_ms > 0, f"no real inference latency from the provider: {usage}"
    assert usage.model == model
    assert reply.text.strip(), "the live model returned empty content"


class _Answer(Struct, frozen=True):
    text: str


def _metered_topology(model_name):
    async def answerer(_given):
        responder = OllamaResponder(model_name, max_tokens=32)
        reply = await responder.respond(ModelRequest(prompt="Reply with a single word: ready"))
        yield reply.usage
        yield _Answer(text=reply.text)

    producer = Producer(answerer, (ModelUsage, _Answer), deterministic=False)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


def _has_answered(envelopes):
    answers = [event["payload"]["text"] for event in envelopes if event["kind"] == _Answer.__name__]
    return bool(answers) and bool(str(answers[-1]).strip())


@pytest.mark.timeout(180)
async def test_assay_aggregates_real_usage_end_to_end(tmp_path, model):
    suite = Suite(
        name="realmodel-smoke",
        version="0.1",
        cases=(Case("c1", {}, True),),
        arms=(Arm(name="baseline", role=BASELINE, build=lambda _case: _metered_topology(model)),),
        oracle=LogProjectionOracle(extract=_has_answered, metric="produced_answer"),
        control_arm="baseline",
        primary_metric="produced_answer",
        null_rule="n/a (smoke test, single arm)",
    )

    report = build_report(suite, await run_suite(suite, tmp_path, trials=1))

    (arm,) = report.arms
    assert report.control_check.state == PASS
    assert arm.model_calls >= 1, "no model call landed on the record"
    assert arm.completion_tokens > 0, "no real completion tokens aggregated into the report"
    assert arm.estimated_usage is False, "real provider usage was mislabeled as a stand-in estimate"
