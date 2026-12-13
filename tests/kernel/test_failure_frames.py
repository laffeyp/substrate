# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 367 — frame-stream pins for the three KERNEL-INTERNAL failure terminals.

Card 361 pinned the two application-surfaced failure paths (`cli_failure`,
`fragment_source_failure`). The kernel's own failure terminals were not pinned: the
RunFinalised a View raising in `update()` writes (`_view_failure`), the one a
writer-internal raise writes (`RunTerminator.record_kernel_error`), and the one a run that goes
quiescent under a never-finalising policy writes (`RunTerminator.fail_stuck_quiescent`).

Stage 4 (card 367) routes all three through the one `AppendCycle._append`, so these pins
guard that the unification left every frame byte-identical. Each pins the whole frame stream
of a deterministic provoker against a committed fixture, using 359's comparator via the 361
helper — the comparator ignores the per-run metadata (`t`, `run_id`, instance ULIDs) and
sentinels the error repr, so these pure in-memory topologies need no normalization beyond the
361 convention. A planted change to a failure frame makes the comparison non-empty
(`test_planted_change_to_a_failure_frame_is_caught`).
"""

from __future__ import annotations

from collections.abc import AsyncIterator, Callable
from enum import StrEnum
from pathlib import Path

from msgspec import Struct

from substrate.kernel.envelope import Subscription
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from substrate.record_views.divergence import all_divergences
from substrate.kernel.termination import quiescence
from substrate.kernel.topology import Initial, Topology
from substrate.kernel.producer import Producer
from substrate.kernel.view import View
from substrate.kernel.names import ViewName
from substrate.kernel.termination import Decision, TerminationPolicy
from substrate.testing import normalize
from substrate.testing import pin_frames

_FIXTURE_DIR = Path(__file__).resolve().parents[1] / "fixtures" / "characterization"


class Ok(Struct, frozen=True):
    n: int


async def _count_three(_input: object) -> object:
    for n in range(3):
        yield Ok(n=n)


def _pinned_body(qualname: str) -> Callable[[object], AsyncIterator[Ok]]:
    """`_count_three` under the body `__qualname__` the committed fixture's manifest records as
    the producer fingerprint (the pre-declaration topologies registered a lambda factory)."""

    async def body(_input: object) -> AsyncIterator[Ok]:
        async for ok in _count_three(_input):
            yield ok

    body.__qualname__ = qualname
    return body


class _Kind(StrEnum):
    """The producer kind the committed fixtures record (a contract on the frame stream)."""

    P = "p"


# ── view_failure: a View that raises in update() finalises the run (sequencer._view_failure) ──
class _BoomView:
    deterministic = True

    def __init__(self) -> None:
        self.subscription = Subscription(kinds=frozenset({"Ok"}))

    def update(self, event: object) -> None:
        raise RuntimeError("view exploded")

    def value(self) -> None:
        return None


def _view_failure_topo() -> Topology:
    p = Producer(_pinned_body("_view_failure_topo.<locals>.<lambda>"), (Ok,), name=_Kind.P)
    return Topology(
        producers=(p,),
        views=(View(ViewName("boom"), _BoomView, lambda raw: raw),),
        initial=(Initial(p, None),),
        termination=quiescence(),
    )


# ── kernel_error: a TerminationPolicy whose decide() raises (RunTerminator.record_kernel_error) ──
class _RaisingPolicy(TerminationPolicy):
    def __init__(self) -> None:
        super().__init__("raising", lambda c: Decision.CONTINUE)

    def decide(self, ctx: object) -> Decision:
        raise RuntimeError("policy exploded")


def _kernel_error_topo() -> Topology:
    p = Producer(_pinned_body("_kernel_error_topo.<locals>.<lambda>"), (Ok,), name=_Kind.P)
    return Topology(producers=(p,), initial=(Initial(p, None),), termination=_RaisingPolicy())


# ── stuck_quiescent: a policy that never finalises leaves the run quiescent forever ──
#    (RunTerminator.fail_stuck_quiescent). The policy name rides the RunFinalised payload, so it is
#    fixed here ("never-finalises") to keep the pinned frame deterministic.
def _never_finalises_topo() -> Topology:
    p = Producer(_pinned_body("_never_finalises_topo.<locals>.<lambda>"), (Ok,), name=_Kind.P)
    return Topology(
        producers=(p,),
        initial=(Initial(p, None),),
        termination=TerminationPolicy("never-finalises", lambda c: Decision.CONTINUE),
    )


async def test_view_failure_frame_stream_is_pinned(tmp_path: Path) -> None:
    root = tmp_path / "view_failure"
    result = await Runtime(root).run(_view_failure_topo())
    assert result.status == "failed"
    diffs = pin_frames(
        normalize(list(read_record(root))), _FIXTURE_DIR / "view_failure.frames.json"
    )
    assert diffs == [], (
        f"view_failure frame stream diverged from the committed fixture: {diffs[:5]}"
    )


async def test_kernel_error_frame_stream_is_pinned(tmp_path: Path) -> None:
    root = tmp_path / "kernel_error"
    result = await Runtime(root).run(_kernel_error_topo())
    assert result.status == "failed"
    diffs = pin_frames(
        normalize(list(read_record(root))), _FIXTURE_DIR / "kernel_error.frames.json"
    )
    assert diffs == [], (
        f"kernel_error frame stream diverged from the committed fixture: {diffs[:5]}"
    )


async def test_stuck_quiescent_frame_stream_is_pinned(tmp_path: Path) -> None:
    root = tmp_path / "stuck_quiescent"
    result = await Runtime(root).run(_never_finalises_topo())
    assert result.status == "failed"
    diffs = pin_frames(
        normalize(list(read_record(root))), _FIXTURE_DIR / "stuck_quiescent.frames.json"
    )
    assert diffs == [], (
        f"stuck_quiescent frame stream diverged from the committed fixture: {diffs[:5]}"
    )


async def test_planted_change_to_a_failure_frame_is_caught(tmp_path: Path) -> None:
    """The pin is sensitive to a payload change on a failure frame: mutate the view_failure
    RunFinalised's `view` field in a fresh run and the comparator reports the divergence at that
    frame. This is the proof that routing the failure terminals through the one append path cannot
    silently alter a recorded frame without a pin turning red.

    Compares the tampered run against the committed fixture directly (not through `pin_frames`),
    so this assertion never writes the fixture — even under `SUBSTRATE_REGENERATE_FIXTURES`."""
    import json

    root = tmp_path / "planted"
    await Runtime(root).run(_view_failure_topo())
    envs = normalize(list(read_record(root)))
    for env in envs:
        if env["kind"] == "substrate.RunFinalised":
            env["payload"]["view"] = "tampered"  # a planted change the committed fixture lacks
    committed = json.loads((_FIXTURE_DIR / "view_failure.frames.json").read_text(encoding="utf-8"))
    diffs = all_divergences(envs, committed, {})
    assert [(d.seq, d.field) for d in diffs] == [(4, "view")], (
        f"the pin failed to catch the planted `view` change; divergences={[(d.seq, d.field) for d in diffs]}"
    )
