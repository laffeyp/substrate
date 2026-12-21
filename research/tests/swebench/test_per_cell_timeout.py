# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the per-repository timeout table and its use in the confirmatory runner."""

from __future__ import annotations

import pytest

from research.swebench.harness import read_swebench_timeouts, timeout_for_instance

_ONE_HOUR = 60 * 60


@pytest.mark.parametrize(
    ("instance_id", "seconds"),
    [
        ("sympy__sympy-12345", 5400),
        ("django__django-98765", 2700),
        ("unknown__repo-1", _ONE_HOUR),
        ("no-owner-1", _ONE_HOUR),
    ],
)
def test_timeout_for_instance_reads_per_repo_from_table(instance_id, seconds):
    table = {"sympy/sympy": 5400, "django/django": 2700}

    assert timeout_for_instance(instance_id, table) == seconds


def test_default_when_table_missing_entry():
    assert timeout_for_instance("nonexistent__repo-99", {}) == _ONE_HOUR


def test_shipped_swebench_timeouts_table_parses():
    table = read_swebench_timeouts()

    assert table["sympy/sympy"] == timeout_for_instance("sympy__sympy-1")
    assert all(isinstance(repo, str) for repo in table)
    assert all(isinstance(seconds, int) and seconds > 0 for seconds in table.values())


def test_runner_wires_per_repo_timeout_via_budget_for_cell(research_root):
    runner = (research_root / "scripts" / "assay_swebench_confirmatory.py").read_text()

    assert "timeout_for_instance(" in runner
    assert "budget_for_cell=_budget_for_cell" in runner
    assert "min(" in runner and "RUN_TIMEOUT" in runner
