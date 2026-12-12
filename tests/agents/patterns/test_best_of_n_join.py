# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
from substrate.kernel.log.record_reader import read_record
from substrate.kernel.runtime import Runtime
from tests.support.best_of_n_parts import draft_factory, topology, validate_factory


async def test_judge_fires_once_per_round_at_the_nth_verdict(tmp_path) -> None:  # type: ignore[no-untyped-def]
    n = 3
    await Runtime(tmp_path / "run").run(
        topology(
            n=n,
            max_rounds=2,
            draft_factory=draft_factory(2),
            validate_factory=validate_factory({1}),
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
