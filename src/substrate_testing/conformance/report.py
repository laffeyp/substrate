# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Runs the 17 conformance checks in order and collects their results into one report."""

from __future__ import annotations

import tempfile
from collections.abc import Awaitable, Callable
from pathlib import Path

from .record_checks import (
    PERFORMANCE_FLOOR,
    check_10_locking,
    check_11_provenance,
    check_12_view_at,
    check_13_divergence,
    check_14_diagnostic_invariance,
    check_15_perf,
    check_16_torn_tail,
    check_17_input_build_failed,
)
from .result import Check, CheckResult, ConformanceReport
from .run_checks import (
    check_1_retry_enrichment,
    check_2_single_cascade,
    check_3_backpressure,
    check_4_invalid_emission,
    check_5_quiescence,
    check_6_replay_roundtrip,
    check_7_export_boundary,
    check_8_quarantine,
    check_9_determinism,
)

_CHECKS: tuple[Callable[[Path], Awaitable[CheckResult]], ...] = (
    check_1_retry_enrichment,
    check_2_single_cascade,
    check_3_backpressure,
    check_4_invalid_emission,
    check_5_quiescence,
    check_6_replay_roundtrip,
    check_7_export_boundary,
    check_8_quarantine,
    check_9_determinism,
    check_10_locking,
    check_11_provenance,
    check_12_view_at,
    check_13_divergence,
    check_14_diagnostic_invariance,
    check_15_perf,
    check_16_torn_tail,
    check_17_input_build_failed,
)


async def run_conformance(*, include_perf: bool = True) -> ConformanceReport:
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="substrate-conformance-") as folder:
        for number, check in enumerate(_CHECKS, start=1):
            if check is check_15_perf and not include_perf:
                results.append(_skipped_performance())
            else:
                results.append(await _result_of(number, check, Path(folder)))
    return ConformanceReport(results=tuple(results))


def _skipped_performance() -> CheckResult:
    return PERFORMANCE_FLOOR.skipped(
        "skipped on this invocation (--no-perf); the dedicated benchmark + the "
        "default `substrate conformance` measure it for real"
    )


async def _result_of(
    number: int, check: Callable[[Path], Awaitable[CheckResult]], folder: Path
) -> CheckResult:
    try:
        return await check(folder / f"check-{number:02d}")
    except Exception as error:  # noqa: BLE001 — a check raising is itself a FAIL, with the error
        name = getattr(check, "__name__", type(check).__name__)
        return Check(number, name).failed(f"check raised: {error!r}")
