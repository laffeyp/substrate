# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the per-repository timeout table and its use in the confirmatory runner."""

from __future__ import annotations


def test_timeout_for_instance_reads_per_repo_from_table():
    from research.swebench.harness import _DEFAULT_TIMEOUT_SECONDS, timeout_for_instance

    table = {"sympy/sympy": 5400, "django/django": 2700}
    assert timeout_for_instance("sympy__sympy-12345", table) == 5400
    assert timeout_for_instance("django__django-98765", table) == 2700
    assert timeout_for_instance("unknown__repo-1", table) == _DEFAULT_TIMEOUT_SECONDS


def test_default_when_table_missing_entry(tmp_path):
    from research.swebench.harness import _DEFAULT_TIMEOUT_SECONDS, timeout_for_instance

    assert timeout_for_instance("nonexistent__repo-99", {}) == _DEFAULT_TIMEOUT_SECONDS


def test_shipped_swebench_timeouts_table_parses():
    from research.swebench.harness import _SWEBENCH_TIMEOUTS_PATH, read_swebench_timeouts

    table = read_swebench_timeouts()
    if _SWEBENCH_TIMEOUTS_PATH.exists():
        assert isinstance(table, dict)
        for k, v in table.items():
            assert isinstance(k, str)
            assert isinstance(v, int)
            assert v > 0


def test_runner_wires_per_repo_timeout_via_budget_for_cell(research_root):
    runner_path = research_root / "scripts" / "assay_swebench_confirmatory.py"
    src = runner_path.read_text()
    assert "timeout_for_instance(" in src, (
        "Sprint 198 wired the per-cell timeout via timeout_for_instance; a regression here "
        "would restore the hardcoded RUN_TIMEOUT for every cell regardless of repo."
    )
    assert "budget_for_cell=_budget_for_cell" in src, (
        "Sprint 199b passes the per-cell budget as a callback into run_suite_with_salvage; "
        "a regression that inlines the timeout would restore the fragility this closed."
    )
    assert "min(" in src and "RUN_TIMEOUT" in src
