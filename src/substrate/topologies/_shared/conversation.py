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

from substrate.kernel.registration import RegistrationError
from substrate.kernel.trigger import PerEvent
from substrate.termination import any_of, threshold_count
from substrate.kernel.termination import quiescence
from substrate.views import KindBuffer
from ...agents.deterministic_responder import DeterministicResponder
from ...agents.ollama.responder import OllamaResponder
from ...agents.model_call import Responder, ModelRequest
from ...kernel.trigger import Ctx, Trigger
from ...kernel.topology import Fragment, Initial, Topology
from ...kernel.producer import Producer
from ...kernel.route import Route, Slot
from ...kernel.view import View
from ...kernel.names import ViewName
from .instruments.repair import (
    REPAIR_OK,
)  # the cue sentinel a speaker reads; instruments live demo-side

_Body = Callable[[Any], AsyncIterator[Any]]
_Factory = Callable[[], _Body]


# Output cap for one conversational turn (see speakers()).
TURN_MAX_TOKENS = 1024


class _Vocab(StrEnum):
    """The conversation engine's pinned names — the ones that are a contract on the record and
    across modules (a speaker reads the transcript View by this name and the staged slots by these
    names), so they pin to a closed enum rather than derive. Derived names (speaker kinds, Trigger
    ids, Route ids) are not here; they fall out of the code."""

    TRANSCRIPT = "transcript"
    SLOT_CG = "cg"
    SLOT_REPAIR = "repair"


# The transcript every speaker reads: a KindBuffer over Turn events, decoded as the raw payload
# tuple (identity) so a reader gets the same `[{speaker, text, round}, ...]` dicts the builder form
# handed it — the speaker body indexes them as dicts, so the View does not convert them to Turn
# Structs. The name pins to `transcript` (enum, not an author literal); it is read by every speaker
# and by the common-ground / grader instruments.
TRANSCRIPT: View[tuple[dict[str, Any], ...]] = View(
    ViewName(_Vocab.TRANSCRIPT.value),
    lambda: KindBuffer("Turn"),
    lambda raw: tuple(raw),
)

# The two Route slots an instrument stages into and the next speaker reads. Pinned to the names the
# speaker reads from `staged` (`cg` / `repair`); `of` only types what a read decodes — a staged
# common-ground value is a list of fact strings, a staged repair value is a `{status, note}` dict.
CG_SLOT: Slot[list[Any]] = Slot(of=list, name=_Vocab.SLOT_CG.value)
REPAIR_SLOT: Slot[dict[str, Any]] = Slot(of=dict, name=_Vocab.SLOT_REPAIR.value)


def speakers(
    systems: list[str], *, walkthrough: bool, model: str, ci_menu: list[str] | None = None
) -> list[Responder]:
    """Build the conversation's speaker Responders from their system prompts — the one helper every
    conversation demo (debate / PD / intel / natural) shares. Walkthrough: a real OllamaResponder
    per speaker carrying its system prompt. CI: a seeded DeterministicResponder per speaker; for a
    game with a typed outcome, `ci_menu` makes the stub emit a real decision-bearing phrase so the
    speaker's outcome function parses a genuine (deterministic) choice — no stand-in fabrication."""
    if walkthrough:
        # One speaker reply is one conversational turn: 1024 tokens (~750 words) is far above any
        # real turn and bounds a looping small model to seconds, not the 300 s read timeout x3
        # that hung test_instrument_ablation_delta for 900 s ().
        return [OllamaResponder(model, system=s, max_tokens=TURN_MAX_TOKENS) for s in systems]
    return [DeterministicResponder(seed=i, menu=ci_menu) for i, _ in enumerate(systems)]


class Turn(Struct, frozen=True):
    speaker: int
    text: str
    round: int


class Converged(Struct, frozen=True):
    by: int  # the speaker who declared convergence (CONVERGED early-stop)


# A per-game OUTCOME extractor: (text, speaker_id, round) -> a typed outcome event the DECIDING
# speaker emits at its OWN mouth (PD's Decision, intel's JointCall), or None. NOT a downstream
# detector parsing another Producer's prose — the player structures its own output into a typed
# event before the bus validates it (F-OBS-2: the decision is attributed to the player, not a
# parser).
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
    """A side-Producer INSTRUMENT as a `Fragment` — the declaration form of the old `b.instrument`
    triple. One Producer fired once per Turn (a `PerEvent` Trigger, always-true), plus an optional
    Route that stages its output into `into` for the next speaker to read. The Producer kind AND the
    Trigger id both pin to `name` (a closed enum), so `t.id == t.starts` holds and
    `web/app/derive/structure.ts` still tags it as an instrument. `factory` is the zero-arg body
    factory the instrument module ships (`common_ground_factory(r)` etc.); the body it returns names
    the Producer's `fingerprint.qualname`. `via` transforms the emitted Struct into the staged value
    (defaults to the Struct itself); omit `into`/`via` for an observation-only instrument (a grader,
    whose events are scored off the bus)."""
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
    # the round advances when the round-robin wraps from speaker N back to speaker 1.
    return turn.round + 1 if turn.speaker >= n else turn.round


def _after_predicate(k: int, n: int, max_rounds: int) -> Callable[[Ctx[Turn]], bool]:
    # fire speaker k+1 after speaker k's Turn, while within the round budget (closure over k/n,
    # so the callback is a clean single-`ctx` lambda — no default-arg trick mypy can't infer).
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
        # the instruments feed the speaker (this is the emergence wiring): the accreted common
        # ground and any requires-repair cue enter the prompt, so a WITH-instruments run produces
        # different turns than the bare run — the natural-conversation ablation's whole point.
        extra = ""
        if cg:
            extra += f"\nCOMMON GROUND SO FAR: {cg}"
        if rep and rep.get("status") != REPAIR_OK:
            extra += f"\nREQUIRES REPAIR: {rep.get('note', '')}"
        # The user message must INSTRUCT the turn, not just dump the transcript: a real model handed
        # a bare transcript "completes" it by echoing the last line (the round-2 echo bug). In CI
        # the deterministic stub hashes the whole prompt, so any wording yields a unique stub — the
        # bug is invisible there and only a real model exposes it. Frame the speaker's task
        # explicitly.
        if prior:
            user_msg = (
                f"You are speaker {speaker_id}. The conversation so far:\n\n{transcript}\n\n"
                f"Write speaker {speaker_id}'s NEXT turn now — advance your own position and respond "
                f"to what was just said. Do not repeat or copy an earlier turn.{extra}"
            )
        else:
            user_msg = f"You are speaker {speaker_id}. Open the conversation.{extra}"
        text = (await responder.respond(ModelRequest(prompt=user_msg))).text
        # strip any leaked transcript label ("S2:", even doubled "S2: S2:") the model copied from
        # the transcript format into its own output — cosmetic, keeps the recorded turn clean.
        text = re.sub(r"^\s*(S\d+:\s*)+", "", text)
        # converge_at is a deterministic CI test hook for the early-stop (Converged) termination
        # path: it names the (speaker, round) that declares convergence. Real-model convergence is
        # NOT wired — no current demo claims it (debate's claim is the two-sided pressure-test, not
        # convergence). A demo that wanted it would emit Converged from its OWN model output here,
        # the same at-the-mouth pattern as outcome_fn — not via a downstream sentinel parser.
        if converge_at is not None and converge_at == (speaker_id, rnd):
            yield Converged(by=speaker_id)
            return
        # cap the recorded turn — generous enough to retain a trailing decision line (PD's
        # "STAY SILENT / TALK", intel's calibrated %); CI stub text is short, so this bounds only
        # verbose real-model turns.
        yield Turn(speaker=speaker_id, text=text[:700], round=rnd)
        # the deciding speaker structures its OWN output into a typed outcome event and emits it
        # HERE — so the record attributes the decision to this player (F-OBS-2), and the bus
        # validates it (F-BUS-6). The parse happens inside the deciding Producer, not in a
        # downstream detector reading this speaker's prose.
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
    """Build an N-speaker turn-based conversation as a frozen `Topology`. `responders` is one
    Responder per speaker (N = len). Speaker 1 opens; a round-robin Trigger fires the next speaker
    on each Turn until `max_rounds` rounds complete; any speaker emitting Converged ends the run
    early. `converge_at` (speaker, round) makes that speaker declare convergence (deterministic
    early-stop for CI).

    `outcome=(Kind, fn)` lets the deciding speaker emit a typed outcome at its own mouth (PD's
    Decision, intel's JointCall). `instruments` are caller-composed `Fragment`s (built with
    `instrument(...)`) — side-Producers fired per Turn (common-ground / repair / grader for the
    natural-conversation ablation); an instrument that stages into a Route slot (`cg` / `repair`)
    feeds the next speaker on its following turn — the same stage-then-read lag as pair_coding. The
    engine knows nothing about which instruments exist — the demo composes them."""

    n = len(responders)
    if n < 2:
        raise RegistrationError("a conversation needs at least 2 speakers")

    # a speaker that owns an outcome declares that kind too, and emits it at its own mouth.
    outcome_schemas: tuple[type[Struct], ...] = (outcome[0],) if outcome else ()
    outcome_fn: _OutcomeFn | None = outcome[1] if outcome else None

    # one speaker Producer per responder: kind derives as `speaker-<i>` (body `speaker` + key=i).
    speaker_producers: list[Producer[Any, Any]] = [
        Producer(
            _speaker_factory(i, r, converge_at, outcome_fn),
            (Turn, Converged, *outcome_schemas),
            key=i,
            deterministic=deterministic,
        )
        for i, r in enumerate(responders, start=1)
    ]

    # one round-robin Trigger per speaker: after speaker k's Turn, fire speaker k+1 (wrapping N->1),
    # carrying the next round and the transcript-so-far, while within the round budget. The id
    # derives as `<next-speaker>-on-turn`; the cyclic k->next map is a bijection, so the N ids are
    # distinct.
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
        # end on the first Converged (early-stop), else on quiescence once the round budget stops
        # the cascade (the watchdog also backstops a wedged speaker — see code_review for the honest
        # bound: quiescence, not a hard deadline).
        termination=any_of(
            threshold_count("Converged", 1),
            quiescence(),
        ),
    )
