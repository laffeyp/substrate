# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""natural_conversation — the emergence ablation (the flagship composition demo).

Two THIN speakers (no character prescription) on one substantive question, over the conversation
engine (`conversation/engine.py`). The demo is the COMPARISON: with `instruments=True`, common
ground accretes and a repair detector fires as a side-effect of every turn — both Routed back into
the speakers — so adjustment-to-the-other compounds; with `instruments=False`, the same prompts
produce two parallel monologues. The DELTA is the demonstration of composition. The WITH record is
in `records/`; the WITHOUT arm's record is in `natural_conversation_bare/records/` (same code, the
`instruments=False` config — `ci_configurations.py` names both so the ablation is a runnable
contrast).
"""

from __future__ import annotations

from enum import StrEnum

from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.model_call import Responder
from substrate.topology.definition import Fragment, Topology
from substrate.examples.conversation.engine import (
    CG_SLOT,
    REPAIR_SLOT,
    TRANSCRIPT,
    conversation_topology,
    instrument,
    speakers,
)
from substrate.examples.conversation.instruments.common_ground import (
    CommonGround,
    common_ground_factory,
)
from substrate.examples.conversation.instruments.grader import Grade, grader_factory
from substrate.examples.conversation.instruments.repair import REPAIR_OK, Repair, repair_factory


class _Instrument(StrEnum):
    COMMON_GROUND = "common-ground"
    REPAIR = "repair"
    GRADER = "grader"


_NC_TOPIC = (
    "Is consciousness substrate-independent — could the same conscious experience arise in "
    "silicon, biological neurons, or a slow paper-and-pencil simulation, or is it tied to the "
    "wetware it evolved in?"
)
_NC_THIN = (
    "You are SPEAKER {n} in a conversation about: {topic} Develop your position incrementally "
    "(one thought per turn); speak directly, no preamble; do not narrate that you are an LLM."
)


def _emergence_instruments(
    *, deterministic: bool, responder: Responder | None = None
) -> list[Fragment]:
    r = responder or DeterministicResponder(seed=999)
    return [
        instrument(
            _Instrument.COMMON_GROUND,
            emits=(CommonGround,),
            factory=common_ground_factory(r),
            input=lambda c: {"transcript": list(c[TRANSCRIPT]), "round": c.event.round},
            deterministic=deterministic,
            into=CG_SLOT,
            via=lambda cg: list(cg.facts),
        ),
        instrument(
            _Instrument.REPAIR,
            emits=(Repair,),
            factory=repair_factory(r, ci_status=REPAIR_OK, alternate=True),
            input=lambda c: {"round": c.event.round},
            deterministic=deterministic,
            into=REPAIR_SLOT,
            via=lambda rep: {"status": rep.status, "note": rep.note},
        ),
        instrument(
            _Instrument.GRADER,
            emits=(Grade,),
            factory=grader_factory(r),
            input=lambda c: {"round": c.event.round, "prior_turns": list(c[TRANSCRIPT])},
            deterministic=deterministic,
        ),
    ]


def natural_conversation_topology(
    *,
    instruments: bool = False,
    walkthrough: bool = False,
    max_rounds: int = 4,
    model: str = "llama3.2:1b",
) -> Topology:
    systems = [_NC_THIN.format(n=i + 1, topic=_NC_TOPIC) for i in range(2)]
    spk = speakers(systems, walkthrough=walkthrough, model=model)
    insts = _emergence_instruments(deterministic=not walkthrough) if instruments else ()
    return conversation_topology(
        spk, max_rounds=max_rounds, deterministic=not walkthrough, instruments=insts
    )
