# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 459 (stage 10, A3): `run_graph`, `replay`, `assert_replayable`, `view_at` and
`decisions_between` read through `Record`.

Each gives one result for an opened `Record`, a record path and an envelope list, on every
committed `ci_mode` record plus the parked-session fixture; and a held `Record` is read once.
"""

from collections import Counter
from pathlib import Path

import pytest

import substrate.kernel.log.read_model as read_model
from substrate.kernel.log.record_reader import read_record
from substrate.record_views.graph import run_graph
from substrate.record_views.provenance import decisions_between, view_at
from substrate.replay import assert_replayable, replay
from substrate.views import KindCount
from substrate.kernel.log.read_model import Record

_ROOT = Path(__file__).resolve().parent.parent.parent
RECORDS = sorted(
    list((_ROOT / "src/substrate/topologies").glob("*/records/ci_mode.record"))
    + list((_ROOT / "src/substrate/agents/patterns").glob("*/records/ci_mode.record"))
) + [_ROOT / "tests/golden/parked_session.record"]


@pytest.mark.parametrize("path", RECORDS, ids=lambda p: p.parent.parent.name + "/" + p.name)
def test_every_projection_agrees_across_record_path_and_envelope_list(path: Path) -> None:
    envs = list(read_record(path))
    last = envs[-1]["seq"]
    counts = Counter(e["kind"] for e in envs)
    for source in (Record.open(path), path, str(path), envs):
        assert run_graph(source) == run_graph(path)
        for level in ("1", "2", "3a"):
            assert replay(source, level) == replay(path, level)  # type: ignore[arg-type]
        assert replay(source, "1").counts == dict(counts)
        assert replay(source, "1").frame_count == len(envs)
        got = decisions_between(source, 0, last)
        assert [(e.seq, e.kind, e.payload) for e in got] == [
            (e["seq"], e["kind"], e["payload"]) for e in envs if e["kind"].startswith("substrate.")
        ]
        assert [e.seq for e in decisions_between(source, 1, 5)] == [
            e["seq"] for e in envs if 1 <= e["seq"] <= 5 and e["kind"].startswith("substrate.")
        ]
        for kind, n in counts.items():
            assert view_at(source, last, KindCount(kind)) == n
        mid = last // 2
        for kind in counts:
            expected = sum(1 for e in envs if e["kind"] == kind and e["seq"] <= mid)
            assert view_at(source, mid, KindCount(kind)) == expected


@pytest.mark.parametrize("path", RECORDS, ids=lambda p: p.parent.parent.name + "/" + p.name)
def test_replay_verdict_is_the_same_through_assert_replayable(path: Path) -> None:
    # replay reads the frames as written: Level 2 re-hashes every recorded input and finds no
    # mismatch on a committed record, and assert_replayable returns the same ReplayResult.
    r2 = replay(Record.open(path), "2")
    assert r2.mismatches == () and r2.decisions_verified > 0
    assert assert_replayable(Record.open(path), "2") == r2


def test_a_held_record_is_read_once(monkeypatch: pytest.MonkeyPatch) -> None:
    path = RECORDS[0]
    reads: list[object] = []
    real = read_model._read_record_raw

    def counting(root, **kw):  # type: ignore[no-untyped-def]
        reads.append(root)
        return real(root, **kw)

    monkeypatch.setattr(read_model, "_read_record_raw", counting)
    rec = Record.open(path)
    run_graph(rec)
    replay(rec, "2")
    view_at(rec, 3, KindCount("substrate.TriggerFired"))
    decisions_between(rec, 0, 9)
    assert len(reads) == 1
