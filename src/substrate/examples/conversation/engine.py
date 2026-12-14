# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Conversation topology — the general N-speaker turn-based substrate (Wave 13).

The shape every conversation demo lifted from the recursive_strategy_refinment precursor
(debate, prisoner's dilemma, intel asymmetry, natural conversation) instantiates: N speaker
Producers take turns; each reads the transcript-so-far and emits one Turn; a round-robin
Trigger fires the next speaker; the run is bounded by a round budget and ended early when any
speaker emits Converged. The precursor hand-rolled this as a cascade scheduler; here it falls
out of Producers + one Trigger per speaker + a transcript View + a threshold termination.

Demos are thin configs over this: debate = two opposing-stipulated responders; prisoner's
dilemma = two responders with asymmetric payoff prompts; intel asymmetry = two responders with
private-knowledge inputs. The system prompts live with each demo; this module is the substrate.

Determinism note: this is TURN-BASED (speaker k+1 fires when speaker k's Turn lands), the
deterministic core. The precursor's concurrent chunked-cascade (all N stream at once, next
fires at a chunk boundary) is the pair_coding pattern; a conversation can adopt it later, but
turn-based keeps the CI record deterministic for Level-2 replay.

Stage 5 of the substrate refactor: `conversation_topology` returns a frozen typed `Topology`
declaration (design review r3 "Topology construction"), not a builder-function callback.
Names derive from the code or pin to the closed `_Vocab` / instrument-name enums where the name is
a contract on the record: speaker kinds derive as `speaker-<i>` (body `speaker` + per-copy key); the
transcript View pins to `transcript` (every speaker and instrument reads it); the round-robin
Triggers derive as `<next-speaker>-on-turn`; the `cg` / `repair` Route slots pin to the names the
speaker reads from `staged`. An instrument is a `Fragment` (one Producer, one `PerEvent` Trigger
pinned to the Producer's kind so `t.id == t.starts` holds for `web/app/derive/structure.ts`, and an
optional Route). The events are byte-identical to the pre-conversion builder's under a committed
derived-name map (only the derived names and `fingerprint.qualname` differ).
"""

from __future__ import annotations

import re
from collections.abc import AsyncIterator, Callable, Iterable, Sequence
from enum import StrEnum
from typing import Any

from msgspec import Struct

from substrate.topology.registration import RegistrationError
from substrate.trigger import PerEvent
from substrate.termination.recipes import any_of, threshold_count
from substrate.termination.policy import quiescence
from substrate.view.standard import KindBuffer
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.models.ollama.responder import OllamaResponder
from substrate.models.model_call import Responder, ModelRequest
from substrate.trigger.context import Ctx
from substrate.trigger import Trigger
from substrate.topology.definition import Fragment, Initial, Topology
from substrate.producer.definition import Producer
from substrate.route import Route, Slot
from substrate.view.definition import View
from substrate._support.names import ViewName
from substrate.examples.conversation.instruments.repair import (
    REPAIR_OK,
)

_Body = Callable[[Any], AsyncIterator[Any]]
_Factory = Callable[[], _Body]


TURN_MAX_TOKENS = 1024


class _Vocab(StrEnum):
    TRANSCRIPT = "transcript"
    SLOT_CG = "cg"
    SLOT_REPAIR = "repair"


TRANSCRIPT: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.TRANSCRIPT.value),
    lambda: KindBuffer("Turn"),
    lambda raw: tuple(raw),
)

CG_SLOT: Slot[list[Any]] = Slot(of=list, name=_Vocab.SLOT_CG.value)
REPAIR_SLOT: Slot[dict[str, Any]] = Slot(of=dict, name=_Vocab.SLOT_REPAIR.value)


def speakers(
    systems: list[str], *, walkthrough: bool, model: str, ci_menu: list[str] | None = None
) -> list[Responder]:
    if walkthrough:
        return [OllamaResponder(model, system=s, max_tokens=TURN_MAX_TOKENS) for s in systems]
    return [DeterministicResponder(seed=i, menu=ci_menu) for i, _ in enumerate(systems)]


class Turn(Struct, frozen=True):
    speaker: int
    text: str
    round: int


class Converged(Struct, frozen=True):
    by: int


_OutcomeFn = Callable[[str, int, int], Any]


def instrument(
    name: StrEnum,
    *,
    emits: Sequence[type[Struct]],
    factory: _Factory,
    input: Callable[[Ctx[Turn]], Any],
    deterministic: bool,
    into: Slot[Any] | None = None,
    via: Callable[[Any], Any] | None = None,
) -> Fragment:
    body = factory()
    prod: Producer[Any, Any] = Producer(body, tuple(emits), name=name, deterministic=deterministic)
    trig: Trigger[Turn, Any] = Trigger(
        on=Turn, start=prod, input=input, policy=PerEvent(), name=name
    )
    routes: tuple[Route[Any, Any], ...] = ()
    if into is not None:
        on0 = emits[0]
        routes = (Route(on=on0, into=into, transform=via or (lambda ev: ev)),)
    return Fragment(producers=(prod,), triggers=(trig,), routes=routes)


def _next_round(turn: Turn, n: int) -> int:
    return turn.round + 1 if turn.speaker >= n else turn.round


def _after_predicate(k: int, n: int, max_rounds: int) -> Callable[[Ctx[Turn]], bool]:
    return lambda c: c.event.speaker == k and _next_round(c.event, n) <= max_rounds


def _after_input(nxt: int, n: int) -> Callable[[Ctx[Turn]], Any]:
    return lambda c: {
        "round": _next_round(c.event, n),
        "speaker_id": nxt,
        "prior_turns": list(c[TRANSCRIPT]),
        "common_ground": c[CG_SLOT],
        "repair": c[REPAIR_SLOT],
    }


def _speaker_factory(
    speaker_id: int,
    responder: Responder,
    converge_at: tuple[int, int] | None,
    outcome_fn: _OutcomeFn | None = None,
) -> _Body:
    async def speaker(inp: Any) -> AsyncIterator[Any]:
        rnd = int(inp.get("round", 1)) if hasattr(inp, "get") else 1
        prior = inp.get("prior_turns", []) if hasattr(inp, "get") else []
        cg = inp.get("common_ground") if hasattr(inp, "get") else None
        rep = inp.get("repair") if hasattr(inp, "get") else None
        transcript = "\n".join(f"S{t['speaker']}: {t['text']}" for t in prior)
        extra = ""
        if cg:
            extra += f"\nCOMMON GROUND SO FAR: {cg}"
        if rep and rep.get("status") != REPAIR_OK:
            extra += f"\nREQUIRES REPAIR: {rep.get('note', '')}"
        if prior:
            user_msg = (
                f"You are speaker {speaker_id}. The conversation so far:\n\n{transcript}\n\n"
                f"Write speaker {speaker_id}'s NEXT turn now — advance your own position and respond "
                f"to what was just said. Do not repeat or copy an earlier turn.{extra}"
            )
        else:
            user_msg = f"You are speaker {speaker_id}. Open the conversation.{extra}"
        text = (await responder.respond(ModelRequest(prompt=user_msg))).text
        text = re.sub(r"^\s*(S\d+:\s*)+", "", text)
        if converge_at is not None and converge_at == (speaker_id, rnd):
            yield Converged(by=speaker_id)
            return
        yield Turn(speaker=speaker_id, text=text[:700], round=rnd)
        if outcome_fn is not None:
            outcome = outcome_fn(text, speaker_id, rnd)
            if outcome is not None:
                yield outcome

    return speaker


def conversation_topology(
    responders: Sequence[Responder],
    *,
    max_rounds: int = 3,
    converge_at: tuple[int, int] | None = None,
    deterministic: bool = True,
    instruments: Iterable[Fragment] = (),
    outcome: tuple[type[Struct], _OutcomeFn] | None = None,
) -> Topology:

    n = len(responders)
    if n < 2:
        raise RegistrationError("a conversation needs at least 2 speakers")

    outcome_schemas: tuple[type[Struct], ...] = (outcome[0],) if outcome else ()
    outcome_fn: _OutcomeFn | None = outcome[1] if outcome else None

    speaker_producers: list[Producer[Any, Any]] = [
        Producer(
            _speaker_factory(i, r, converge_at, outcome_fn),
            (Turn, Converged, *outcome_schemas),
            key=i,
            deterministic=deterministic,
        )
        for i, r in enumerate(responders, start=1)
    ]

    round_robin: list[Trigger[Turn, Any]] = []
    for k in range(1, n + 1):
        nxt = k + 1 if k < n else 1
        round_robin.append(
            Trigger(
                on=Turn,
                start=speaker_producers[nxt - 1],
                when=_after_predicate(k, n, max_rounds),
                input=_after_input(nxt, n),
                policy=PerEvent(),
            )
        )

    inst = tuple(instruments)
    return Topology(
        producers=(*speaker_producers, *(p for f in inst for p in f.producers)),
        views=(TRANSCRIPT, *(v for f in inst for v in f.views)),
        triggers=(*(t for f in inst for t in f.triggers), *round_robin),
        routes=tuple(r for f in inst for r in f.routes),
        initial=(Initial(speaker_producers[0], {"round": 1, "prior_turns": []}),),
        termination=any_of(
            threshold_count("Converged", 1),
            quiescence(),
        ),
    )
