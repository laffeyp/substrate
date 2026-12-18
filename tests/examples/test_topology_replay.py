# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that three bundled topologies replay at Level 2 and that Level 3b is not implemented."""

import pytest

from substrate.runtime.execution import Runtime
from substrate.record.replay import assert_replayable, replay
from substrate.models.deterministic_responder import DeterministicResponder
from substrate.topologies.code_review import DEFAULT_ROLES, code_review_topology
from substrate.examples.pair_coding import pair_coding_topology
from substrate.examples.recursive_decomposition import recursive_decomposition_topology


def _code_review():
    return code_review_topology(
        "def f(x):\n    return x / 0\n",
        responders={r: DeterministicResponder(seed=i) for i, r in enumerate(DEFAULT_ROLES)},
        judge=DeterministicResponder(seed=99),
        quorum=3,
    )


def _pair_coding():
    return pair_coding_topology(
        "write solve()",
        driver_model=DeterministicResponder(seed=1),
        navigator_model=DeterministicResponder(seed=2),
        chunks=["def solve(x):\n", "    y = x + 1\n", "    return y\n"],
    )


def _recursive():
    return recursive_decomposition_topology(
        "build a feature",
        solver_model=DeterministicResponder(seed=3),
        max_depth=2,
        fanout=2,
    )


@pytest.mark.timeout(15)
@pytest.mark.parametrize(
    "name,thunk",
    [("code_review", _code_review), ("pair_coding", _pair_coding), ("recursive", _recursive)],
)
async def test_ci_record_replays_level_2(tmp_path, name, thunk):
    root = tmp_path / name
    await Runtime(root).run(thunk())
    result = assert_replayable(root, "2")
    assert result.level == "2"
    assert result.decisions_verified > 0
    assert not result.mismatches
    with pytest.raises(NotImplementedError):
        replay(root, "3b")
