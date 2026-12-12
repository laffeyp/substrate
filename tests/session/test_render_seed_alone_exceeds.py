# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 208 — seed-alone-exceeds guard fires exactly one SessionWarning at open.

Since K263 the `session_prompt` producer writes the warning. On a session with no prompt
source, the producer and its `initial` are registered only when
`count_tokens(seed) + count_tokens(per_turn) > driver_context_tokens * 0.6`. The producer
emits one `SessionWarning{kind:"seed_alone_exceeds"}` and completes, so the vocabulary-lock
§F #6 cadence "at most once per (session_id, condition_kind)" holds by construction — no
trigger re-fires it.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.registration import Registration
from substrate.replay import assert_replayable
from substrate.termination import threshold_count
from substrate.agents.deterministic_responder import DeterministicResponder
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.testing import assert_event
from substrate.session import SessionWarning, session_topology
from substrate.session.vocabulary import SessionProducerKind

from tests.support._text import varied_text
from tests.support.session_build import session_config

# A short scripted run inside one K-window: the documented exception to session_topology's
# record_root warning (UI sprint 107 states it here instead of letting it print on every run).
pytestmark = pytest.mark.filterwarnings(r"ignore:session_topology\(record_root=None\)")


def _open(
    *,
    seed: str,
    driver_context_tokens: int,
    per_turn: str = "",
    session_id: str = "sess-1",
) -> Registration:
    return session_topology(
        config=session_config(
            driver=DeterministicResponder("x"),
            driver_context_tokens=driver_context_tokens,
            seed=seed,
            per_turn=per_turn,
            tools={},
            session_id=session_id,
            workspace_path="/tmp/x",
        )
    ).to_registration()


def test_small_seed_still_arms_the_initial() -> None:
    """K299 (§ V): session_prompt runs in every session, since it records mid-session changes;
    a small seed no longer leaves it out (the warning itself is the seed-size tests' subject)."""
    reg = _open(seed="you are a companion", driver_context_tokens=32768)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


def test_seed_exceeding_headroom_arms_the_initial() -> None:
    # driver_context_tokens=4096 → headroom 2457 tokens; a 20,000-character seed counts 5,269
    # tokens.
    reg = _open(seed=varied_text(20000), driver_context_tokens=4096)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


def test_seed_plus_per_turn_crossing_boundary_arms_the_initial() -> None:
    # A 12,000-character seed alone (3,163 tokens) fits under headroom (12288 * 0.6 = 7372).
    # Add a 20,000-character per_turn (5,269 tokens) → 8,432 tokens, past headroom.
    reg = _open(seed=varied_text(12000), per_turn=varied_text(20000), driver_context_tokens=12288)
    kinds = {i.kind for i in reg.initials}
    assert SessionProducerKind.SESSION_PROMPT in kinds


@pytest.mark.asyncio
async def test_session_prompt_emits_exactly_one_warning_and_completes(tmp_path: Path) -> None:
    """The registered `session_prompt` producer emits one `SessionWarning` and
    completes. Cadence "at most once per (session_id, condition_kind)" holds
    structurally — no trigger re-fires it. Test fires the producer inside a
    minimal topology built directly from `session_topology`'s registration.
    """
    reg = _open(
        seed=varied_text(20000),
        driver_context_tokens=4096,
        session_id="sess-warn",
    )
    warning_reg = reg.producer_kinds[SessionProducerKind.SESSION_PROMPT]

    # Declare `[SessionWarning]` directly rather than destructuring
    # `warning_reg.schemas.values()` — reaching into ProducerKindReg's tuple shape
    # would rot if the substrate ever grew the tuple. With no prompt source, SessionWarning
    # is the one Struct the session_prompt producer emits.
    session_prompt: Producer[Any, Any] = Producer(
        warning_reg.factory(), (SessionWarning,), deterministic=True
    )
    solo_topo = Topology(
        producers=(session_prompt,),
        initial=(Initial(session_prompt, input={}),),
        termination=threshold_count("SessionWarning", 1),
    )

    record_root = tmp_path / "sess-warn"
    await Runtime(record_root).run(solo_topo)
    # Exactly-one contract via assert_sequence over the payload-carrying kinds.
    payload_kinds = [
        e["kind"] for e in read_record(record_root) if not e["kind"].startswith("substrate.")
    ]
    assert payload_kinds == ["SessionWarning"]
    # Payload assertions via the F-API-4 primitive. `SessionWarning.kind` collides
    # with `assert_event`'s positional `kind` parameter, so filter on the fields
    # the primitive can address and verify `payload["kind"]` on the returned
    # envelope directly.
    warning = assert_event(
        record_root,
        "SessionWarning",
        session_id="sess-warn",
        driver_context_tokens=4096,
    )
    assert warning["payload"]["kind"] == "seed_alone_exceeds"
    assert warning["payload"]["seed_tokens"] > warning["payload"]["driver_context_tokens"] * 0.6
    # The session_prompt producer is declared deterministic; the record must replay byte-identical.
    assert_replayable(record_root, "3a")
