# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the cell runners catch Exception, never BaseException, and halt on interrupts."""

from __future__ import annotations

import ast
from pathlib import Path


def _caught_names(path: Path) -> list[str]:
    return [
        node.type.id
        for node in ast.walk(ast.parse(path.read_text()))
        if isinstance(node, ast.ExceptHandler) and isinstance(node.type, ast.Name)
    ]


def test_run_suite_with_salvage_narrows_to_exception_not_baseexception(
    research_root: Path,
) -> None:
    src_path = research_root / "assay" / "run.py"
    caught = _caught_names(src_path)
    assert caught.count("Exception") >= 2, (
        f"{src_path}: run_suite_with_salvage must catch `Exception` at the salvage and "
        "run branches. WORKING_AGREEMENT.md § 'SWE-bench external substrates' "
        "invariant: no BaseException around a boundary call."
    )
    assert "BaseException" not in caught, (
        f"{src_path}: contains `except BaseException`. Narrow to `except Exception` — "
        "every typed exception the classifier handles inherits from Exception; the "
        "BaseException scope only swallows KeyboardInterrupt / SystemExit / "
        "asyncio.CancelledError, the exact class-of-failure the invariant guards against."
    )


def test_confirmatory_runner_carries_no_baseexception_catches(research_root: Path) -> None:
    runner_path = research_root / "scripts" / "assay_swebench_confirmatory.py"
    assert "BaseException" not in _caught_names(runner_path), (
        f"{runner_path}: contains `except BaseException`. Same invariant as "
        "run_suite_with_salvage — narrow to `except Exception`."
    )


def test_classify_cell_error_halts_on_keyboard_interrupt() -> None:
    from research.swebench.confirmatory import classify_cell_error

    reason, should_halt = classify_cell_error(KeyboardInterrupt())
    assert should_halt is True, (
        "classify_cell_error(KeyboardInterrupt()) must return halt=True so a "
        "real Ctrl-C unwinds the sweep instead of writing a NO_VERDICT row and "
        "continuing. Sprint 169 pins this via the narrow at the catch site AND "
        "via this classifier contract."
    )
    assert reason == "unclassified_error", (
        f"expected `_ERROR_UNCLASSIFIED` ('unclassified_error') for KeyboardInterrupt, "
        f"got {reason!r}"
    )


def test_classify_cell_error_halts_on_system_exit() -> None:
    from research.swebench.confirmatory import classify_cell_error

    reason, should_halt = classify_cell_error(SystemExit(1))
    assert should_halt is True
    assert reason == "unclassified_error"
