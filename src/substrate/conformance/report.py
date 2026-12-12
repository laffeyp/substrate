# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""The 17-check conformance suite — the v1.0 release gate (product §7; CT-5 spine).

Each check builds the smallest canonical topology that exercises one product-§7 property,
runs it, and asserts the property over the resulting RECORD (the product surface), returning
a typed CheckResult. Most properties are already proven per-wave in the test suite; this
module ASSEMBLES them behind one runnable gate (`substrate conformance`).

Three-state status — honesty over green-ness (the whole point of the A1 amendment):
  - PASS     the property holds.
  - FAIL     the property does not hold (the suite, and the CLI, exit non-zero).
  - DEFERRED the check is an explicit, spec-amended deferral (check 6, Level-3b byte-identity
             — product amendment A1.1). A DEFERRED check is NOT a pass and NOT a fail: it is
             surfaced distinctly, and the release-gate caller decides (v1.0 ships with
             check 6 deferred per A1.1). A deferred check must NEVER read as green — that is
             exactly the silent-pass the amendment exists to prevent.

The suite is pure-async and self-contained (it constructs its own topologies in a temp
dir); `substrate conformance` drives it via the CLI.
"""

from __future__ import annotations

import tempfile
from pathlib import Path
from typing import Awaitable, Callable

from .record_checks import (
    _check_10_locking,
    _check_11_provenance,
    _check_12_view_at,
    _check_13_divergence,
    _check_14_diagnostic_invariance,
    _check_15_perf,
    _check_16_torn_tail,
    _check_17_input_build_failed,
)
from .result import CheckResult, ConformanceReport, Status
from .run_checks import (
    _check_1_retry_enrichment,
    _check_2_single_cascade,
    _check_3_backpressure,
    _check_4_invalid_emission,
    _check_5_quiescence,
    _check_6_replay_roundtrip,
    _check_7_export_boundary,
    _check_8_quarantine,
    _check_9_determinism,
)


_CHECKS: tuple[Callable[[Path], Awaitable[CheckResult]], ...] = (
    _check_1_retry_enrichment,
    _check_2_single_cascade,
    _check_3_backpressure,
    _check_4_invalid_emission,
    _check_5_quiescence,
    _check_6_replay_roundtrip,
    _check_7_export_boundary,
    _check_8_quarantine,
    _check_9_determinism,
    _check_10_locking,
    _check_11_provenance,
    _check_12_view_at,
    _check_13_divergence,
    _check_14_diagnostic_invariance,
    _check_15_perf,
    _check_16_torn_tail,
    _check_17_input_build_failed,
)


async def run_conformance(*, include_perf: bool = True) -> ConformanceReport:
    """Run all 17 conformance checks, each in its own temp record root. Returns a typed
    report; the caller (the CLI / CI) decides the exit policy. `include_perf=False` skips the
    perf floor probe (check 15) — used where the dedicated benchmark covers it."""
    results: list[CheckResult] = []
    with tempfile.TemporaryDirectory(prefix="substrate-conformance-") as tmp:
        base = Path(tmp)
        for i, check in enumerate(_CHECKS, start=1):
            if i == 15 and not include_perf:
                # SKIPPED (run-time skip), NOT DEFERRED (spec-amended) — a --no-perf skip is
                # not a ruled deferral (review #5 FIX B). The default `substrate conformance`
                # (no --no-perf) DOES run it and FAILs honestly if the floor is unmet.
                results.append(
                    CheckResult(
                        15,
                        "Performance floor (N-PERF-1)",
                        Status.SKIPPED,
                        "skipped on this invocation (--no-perf); the dedicated benchmark + the "
                        "default `substrate conformance` measure it for real",
                    )
                )
                continue
            root = base / f"check-{i:02d}"
            try:
                results.append(await check(root))
            except Exception as exc:  # noqa: BLE001 — a check raising is itself a FAIL, with the error
                results.append(
                    CheckResult(i, check.__name__, Status.FAIL, f"check raised: {exc!r}")
                )
    return ConformanceReport(results=tuple(results))
