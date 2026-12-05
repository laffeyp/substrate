# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 449 — `Join`, the named fan-in (stage 9, card 1).

Unit: `Join.ready` is false at count-1 and true at count, grouped by `key`, on both trigger APIs
(the raw `TriggerContext` and the typed `Ctx`). Observation: `best_of_n`'s `judge` Trigger fires
once per round, on the round's nth Verdict, with the `{round, verdicts}` input, through `Join`.
"""

from types import SimpleNamespace
from typing import Any

from substrate.kernel.log.record import read_record
from substrate.kernel.runtime import Runtime
from substrate.kernel.trigger import Ctx
from substrate.joins import Join
from substrate.topologies.best_of_n import VERDICTS
from substrate.topologies.coding_flow import Verdict
from tests.topologies.best_of_n.test_best_of_n import _draft_factory, _topology, _validate_factory


def _verdict(rnd: int, slot: int) -> dict[str, Any]:
    return {
        "round": rnd,
        "slot": slot,
        "passed": False,
        "returncode": 1,
        "summary": "fail",
        "source": "gate",
    }


def _raw(items: list[dict[str, Any]], current: dict[str, Any]) -> Any:
    """A stand-in `TriggerContext`: the `verdicts` View's value and the current event's payload."""
    return SimpleNamespace(
        views={"verdicts": SimpleNamespace(value=lambda: items)},
        event=SimpleNamespace(payload=current),
        staged={},
    )


def _join(n: int) -> Join:
    return Join(on=Verdict, view=VERDICTS, key=lambda v: int(v["round"]), count=n)


def test_join_names_the_kind_it_counts() -> None:
    assert _join(3).kind == "Verdict"


def test_ready_is_false_at_count_minus_one_and_true_at_count_raw_api() -> None:
    j = _join(3)
    items = [_verdict(1, 0), _verdict(1, 1)]
    assert not j.ready(_raw(items, items[-1]))
    items.append(_verdict(1, 2))
    assert j.ready(_raw(items, items[-1]))


def test_ready_is_false_at_count_minus_one_and_true_at_count_typed_api() -> None:
    j = _join(3)
    items = [_verdict(1, 0), _verdict(1, 1)]
    assert not j.ready_in(Ctx(_raw(items, items[-1]), Verdict))
    items.append(_verdict(1, 2))
    assert j.ready_in(Ctx(_raw(items, items[-1]), Verdict))


def test_groups_by_key_and_keeps_view_order() -> None:
    j = _join(2)
    items = [_verdict(1, 0), _verdict(2, 0), _verdict(1, 1), _verdict(2, 1), _verdict(1, 2)]
    # the current event is round 2's first verdict: round 1's three do not count toward it
    cur = items[1]
    assert j.group(_raw(items[:2], cur)) == [items[1]]
    assert not j.ready(_raw(items[:2], cur))
    # round 1 has 3 (>= 2); its group is the round's verdicts in arrival order
    assert j.group(_raw(items, items[4])) == [items[0], items[2], items[4]]
    assert j.group_in(Ctx(_raw(items, items[4]), Verdict)) == [items[0], items[2], items[4]]


async def test_judge_fires_once_per_round_at_the_nth_verdict(tmp_path) -> None:  # type: ignore[no-untyped-def]
    n = 3
    await Runtime(tmp_path / "run").run(
        _topology(
            n=n,
            max_rounds=2,
            draft_factory=_draft_factory(2),
            validate_factory=_validate_factory({1}),
        )
    )
    events = list(read_record(tmp_path / "run"))
    verdict_seqs = {1: [], 2: []}
    for e in events:
        if e["kind"] == "Verdict":
            verdict_seqs[e["payload"]["round"]].append(e["seq"])
    fired = [
        e
        for e in events
        if e["kind"] == "substrate.TriggerFired" and e["payload"]["trigger_id"] == "judge"
    ]
    assert len(fired) == 2  # once per round, not once per verdict
    for rnd, firing in zip((1, 2), fired, strict=True):
        assert len(verdict_seqs[rnd]) == n
        # the firing is caused by the round's nth verdict: its seq follows that verdict's
        assert verdict_seqs[rnd][-1] < firing["seq"]
        assert not any(s > firing["seq"] for s in verdict_seqs[rnd])
        inp = firing["payload"]["resolved_input"]
        assert set(inp) == {"round", "verdicts"} and inp["round"] == rnd
        assert [v["slot"] for v in inp["verdicts"]] == [0, 1, 2]
        assert all(v["round"] == rnd for v in inp["verdicts"])
