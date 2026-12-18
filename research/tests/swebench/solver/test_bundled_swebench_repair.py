# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests the SWE-bench repair CI factory and its committed run record."""

from __future__ import annotations

from research.swebench.solver.ci_configuration import swebench_repair_ci
from substrate.topology.definition import Topology
from substrate.record.record_reader import read_record


def test_swebench_repair_factory_returns_a_topology(monkeypatch, tmp_path):
    monkeypatch.setenv("SUBSTRATE_CI_FIXTURE_ROOT", str(tmp_path / "fixtures"))
    topo = swebench_repair_ci()
    assert isinstance(topo, Topology)


def test_swebench_repair_committed_ci_record_reads_cleanly(research_root):
    record_root = research_root / "swebench" / "solver" / "records" / "ci_mode.record"
    assert record_root.exists(), (
        f"expected committed CI record at {record_root}. Run "
        "`uv run python scripts/gen_topology_records.py` to regenerate."
    )
    events = list(read_record(record_root))
    kinds = [e["kind"] for e in events]
    assert "substrate.RunStarted" in kinds
    assert "substrate.RunFinalised" in kinds
    assert "RepairSummary" in kinds, (
        f"CI record must contain the topology's terminal RepairSummary event; "
        f"got kinds={sorted(set(kinds))}"
    )
    assert any(k == "Candidate" for k in kinds)
    assert any(k == "Verdict" for k in kinds)
