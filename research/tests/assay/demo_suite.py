# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A suite of two cases and two arms without a model: one arm answers both, the control one."""

from __future__ import annotations

from msgspec import Struct

from research.assay import BASELINE, FULL, Arm, Case, LogProjectionOracle, Suite
from substrate import Initial, Producer, Topology, all_completed
from substrate_language_models.deterministic_responder import DeterministicResponder
from substrate_language_models.model_call import ModelRequest, ModelUsage


class Final(Struct, frozen=True):
    text: str


def answer_topology(answer):
    responder = DeterministicResponder(seed=0)

    async def answerer(_given):
        reply = await responder.respond(ModelRequest(prompt="decide"))
        yield reply.usage
        yield Final(text=answer)

    producer = Producer(answerer, (ModelUsage, Final), deterministic=True)
    return Topology(
        producers=(producer,),
        initial=(Initial(producer, input=None),),
        termination=all_completed(),
    )


def final_text(envelopes):
    finals = [event for event in envelopes if event["kind"] == Final.__name__]
    return finals[-1]["payload"]["text"] if finals else None


def demo_suite() -> Suite:
    return Suite(
        name="demo",
        version="0.1",
        cases=(Case("a", {}, "20"), Case("b", {}, "30")),
        arms=(
            Arm(name="baseline", role=BASELINE, build=lambda _case: answer_topology("20")),
            Arm(name="full", role=FULL, build=lambda case: answer_topology(case.ground_truth)),
        ),
        oracle=LogProjectionOracle(extract=final_text, metric="exact_match"),
        control_arm="baseline",
        primary_metric="exact_match",
        null_rule="report NULL if the primary-endpoint 95% CI crosses zero at the trial budget",
    )
