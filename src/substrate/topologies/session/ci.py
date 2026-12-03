# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""CI-mode wrapper for `session_topology` — sprint 209b.

`session_topology`'s production termination is `pause_await_input(Returned)` — the
correct shape for a driver conversation that yields between turns. That shape
does not finalise via a single `.run()`, so `scripts/gen_topology_records.py`
cannot generate a bundled CI record from `session_topology` alone.

`ci_session_topology(turns=[...])` composes over `session_topology` with three
additions: (1) a `driver_stepper` producer that yields one `UserMessage` per
firing, indexed by turn; (2) an `initial("driver_stepper", ...)` binding that
opens the first turn on `.run()`; (3) a `driver-stepper-on-returned` trigger that fires
the next turn's `UserMessage` on every turn end (`Returned`, or `Park` on an old record)
until the script exhausts. The
last entry in `turns` is `/exit`, which the existing `end-on-exit` trigger
converts to `SessionEnded(reason="user_exit")`; the `SessionConfig` carries
`termination=threshold_count("SessionEnded", 1)`, so `session_topology` sets that termination once
and the run finalises cleanly on that event.

Everything else — the Structs, producers, triggers, views and the `_refuse_all_completed`
guard — comes from `session_topology` unchanged. The CI record is a byte-stable proof of the
wiring end to end.
"""

from __future__ import annotations

from collections.abc import AsyncIterator
from enum import StrEnum
from pathlib import Path
from typing import Any

from ... import api
from ...adapters import DeterministicResponder
from ...declaration import Ctx, Initial, Producer, Topology, Trigger
from ..tool_loop.tools import CALCULATOR
from . import Park, Returned, UserMessage, session_topology
from .config import SessionConfig
from .vocabulary import (
    PRODUCER_KIND_DRIVER_STEPPER,
    SESSION_ENDED,
    TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED,
)

_CI_SESSION_ID = "s_CI"
_CI_SEED = "you are a companion in a terminal session"
_CI_WORKSPACE = "/tmp/session-ci"  # noqa: S108 — a label on the record; the CI tools (add, mul) touch no files
_CI_TURNS_DEFAULT: tuple[str, ...] = (
    "what is (2 + 3) times 4?",
    "and now what is 6 minus 5?",
    "/exit",
)


class _CiVocab(StrEnum):
    """The driver_stepper Producer kind and its Trigger id, pinned to the committed record: the
    constants in `vocabulary.py` that the session tests and the daemon read by name."""

    DRIVER_STEPPER = PRODUCER_KIND_DRIVER_STEPPER
    T_DRIVER_STEPPER_ON_RETURNED = TRIGGER_ID_DRIVER_STEPPER_ON_RETURNED


def _ci_stepper_factory(turns: tuple[str, ...]) -> Any:
    async def _stepper(inp: Any) -> AsyncIterator[UserMessage]:
        turn_index = int(inp.get("turn_index", 0)) if hasattr(inp, "get") else 0
        if turn_index >= len(turns):
            return
        text = turns[turn_index]
        yield UserMessage(
            text=text,
            turn_index=turn_index,
            assembled_prompt="",
            slash_source="ci",
        )

    # The committed `session`/`daily` records fingerprint this kind by the qualname of the factory
    # lambda the builder form registered. The manifest reads a declared Producer's qualname from its
    # body, so the body carries that qualname to keep both records byte-identical. Renaming it is a
    # record regeneration, a separate change.
    _stepper.__qualname__ = "_ci_stepper_factory.<locals>.<lambda>"
    return _stepper


def ci_session_topology(
    *,
    turns: tuple[str, ...] = _CI_TURNS_DEFAULT,
    session_id: str = _CI_SESSION_ID,
    per_turn: str = "",
    role: str | None = None,
    role_repo_root: Path | None = None,
    bundle: str | None = None,
    parent_context: dict[str, Any] | None = None,
) -> Topology:
    """Build a CI-mode wrapper around `session_topology` that finalises in one `.run()`.

    `turns` is the ordered list of `UserMessage.text` values the driver_stepper
    walks. The last entry MUST be `/exit`; the existing `end-on-exit` trigger
    routes it to `session_end` → `SessionEnded(reason="user_exit")`, and the
    wrapper's `threshold_count("SessionEnded", 1)` termination finalises the
    run on that event. The default script is three turns: two calculator
    questions plus `/exit`.
    """
    if not turns or turns[-1] != "/exit":
        raise api.RegistrationError(
            f"ci_session_topology: turns[-1] must be '/exit' (got {turns[-1]!r}); "
            "the CI record needs a clean finalisation via end-on-exit → SessionEnded."
        )

    cfg = SessionConfig(
        driver=DeterministicResponder(seed=0),
        driver_name="deterministic",
        driver_context_tokens=4096,
        seed=_CI_SEED,
        tools=CALCULATOR,
        per_turn=per_turn,
        max_turns=200,
        turn_max_steps=8,
        session_id=session_id,
        workspace_path=_CI_WORKSPACE,
        script=None,
        role=role,
        role_repo_root=role_repo_root,
        bundle=bundle,
        parent_context=parent_context,
        termination=api.threshold_count(SESSION_ENDED, 1),
    )
    base = session_topology(config=cfg)

    # `_stepper` reads `turn_index` from its input and keeps no state across firings, so it is a
    # plain body, not a `state` factory.
    driver_stepper: Producer[Any, Any] = Producer(
        _ci_stepper_factory(turns),
        (UserMessage,),
        name=_CiVocab.DRIVER_STEPPER,
        deterministic=True,
    )

    # A turn end is `Returned`, or `Park` on a record written before v0.3. Both carry
    # `turn_index`; the event decodes as `Returned` (the first of `on`), which reads it.
    def _more_turns(c: Ctx[Returned]) -> bool:
        return c.event.turn_index + 1 < len(turns)

    returned_trigger: Trigger[Returned, Any] = Trigger(
        on=(Returned, Park),
        start=driver_stepper,
        when=_more_turns,
        input=lambda c: {"turn_index": c.event.turn_index + 1},
        name=_CiVocab.T_DRIVER_STEPPER_ON_RETURNED,
        policy=api.PerEvent(),
    )

    return Topology(
        producers=base.producers + (driver_stepper,),
        views=base.views,
        triggers=base.triggers + (returned_trigger,),
        routes=base.routes,
        initial=base.initial + (Initial(driver_stepper, {"turn_index": 0}),),
        termination=base.termination,
        baseline=base.baseline,
        # `Park` is read from a pre-v0.3 record only; no Producer emits it, so it is declared external.
        external=base.external + (Park,),
    )
