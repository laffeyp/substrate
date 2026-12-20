# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the append-rate probe, and the throughput floor when SUBSTRATE_PERF_GATE is set."""

import os

import pytest

from substrate_testing.conformance.performance import measure_append_rate

_FLOOR = 40_000


@pytest.mark.skipif(
    not os.environ.get("SUBSTRATE_PERF_GATE"),
    reason="throughput is hardware/contention-sensitive; the floor is gated at release via "
    "`substrate conformance` check 15. Opt in deliberately on a controlled box with "
    "SUBSTRATE_PERF_GATE=1.",
)
@pytest.mark.timeout(60)
async def test_n_perf_1_floor_reference_shape(tmp_path):
    rate, n = await measure_append_rate(tmp_path / "perf", burst=20_000)
    print(f"\nN-PERF-1 reference shape: {rate:,.0f} appends/sec (n={n}, floor {_FLOOR:,})")
    assert rate >= _FLOOR, f"{rate:,.0f} appends/sec < floor {_FLOOR:,} (measured, not fudged)"


@pytest.mark.timeout(60)
async def test_perf_probe_runs_and_reports_a_real_number(tmp_path):
    rate, n = await measure_append_rate(tmp_path / "perf", burst=5_000)
    assert n >= 5_000
    assert rate > 0
