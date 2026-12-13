# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""A coding gate that times out leaves no process behind.

`subprocess.run(shell=True, timeout=…)` killed only the shell; the candidate's grandchildren kept
running in a deleted sandbox (lens audit F176: measured with `sleep 8; echo done` and
`sleep 8 & wait` under a 1 s timeout, both `sleep` processes survived).
"""

from __future__ import annotations

import os
import subprocess
import time

import pytest

from substrate.agents.patterns.coding_flow.gate import run_gate


def _sleepers(tag: str) -> list[str]:
    out = subprocess.run(["ps", "-axo", "command="], capture_output=True, text=True).stdout
    return [line for line in out.splitlines() if tag in line and "ps -axo" not in line]


@pytest.mark.parametrize("gate", ["sleep 8.{tag}; echo done", "sleep 8.{tag} & wait"])
def test_a_timed_out_gate_leaves_no_grandchild(gate: str) -> None:
    tag = str(time.monotonic_ns() % 10_000_000).zfill(7)
    result = run_gate({"a.txt": "x"}, gate.format(tag=tag), timeout=1.0)
    assert not result.passed and "timed out" in result.summary
    deadline = time.monotonic() + 3
    while _sleepers(f"sleep 8.{tag}") and time.monotonic() < deadline:
        time.sleep(0.05)
    assert _sleepers(f"sleep 8.{tag}") == []


def test_a_group_that_ended_before_the_kill_still_answers_timed_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    kill_group = os.killpg

    def kill_then_refuse(group: int, number: int) -> None:
        kill_group(group, number)
        raise PermissionError(1, "Operation not permitted")

    monkeypatch.setattr(os, "killpg", kill_then_refuse)
    result = run_gate({"a.txt": "x"}, "sleep 8", timeout=0.5)
    assert not result.passed and "timed out" in result.summary
