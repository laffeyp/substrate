# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A two-stage topology that pauses for an `ApprovalGranted` event and resumes on it."""

from enum import StrEnum

from msgspec import Struct

from substrate.producer.input_producer import input_producer
from substrate.producer.producer import Producer
from substrate.topology.topology import Initial, Topology
from substrate.trigger import PerEvent, Trigger
from substrate.termination.recipes import any_of, pause_await_input
from substrate.termination.policy import quiescence


class Stage1Done(Struct, frozen=True):
    value: int


class Stage2Done(Struct, frozen=True):
    value: int


class ApprovalGranted(Struct, frozen=True):
    approved: bool


async def stage1(_input):
    yield Stage1Done(value=1)


async def stage2(inp):
    yield Stage2Done(value=inp["value"] + 1)


def paused_when(context):
    return context.counts("Stage1Done") >= 1 and context.counts("ApprovalGranted") == 0


class _TriggerId(StrEnum):
    ON_APPROVAL = "on-approval"


stage1.__qualname__ = "pause_resume_topology.<locals>.<lambda>"
stage2.__qualname__ = "pause_resume_topology.<locals>.<lambda>"

stage1_producer = Producer(stage1, (Stage1Done,))
stage2_producer = Producer(stage2, (Stage2Done,))
approver = input_producer(ApprovalGranted)


def on_approval_trigger() -> Trigger:
    return Trigger(
        on=ApprovalGranted,
        when=lambda context: bool(context.event.approved),
        start=stage2_producer,
        input=lambda context: {"value": 1},
        policy=PerEvent(),
        name=_TriggerId.ON_APPROVAL,
    )


pause_resume_topology = Topology(
    producers=(stage1_producer, stage2_producer, approver),
    initial=(Initial(stage1_producer, input=None),),
    triggers=(on_approval_trigger(),),
    termination=any_of(
        pause_await_input(paused_when, resume_condition="ApprovalGranted"),
        quiescence(),
    ),
)
