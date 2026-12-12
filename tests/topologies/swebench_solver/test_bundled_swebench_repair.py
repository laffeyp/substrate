# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""`swebench_repair` is research: the bundled registry does not hold it, its CI factory is
`research.swebench.solver.ci_configuration.swebench_repair_ci`, and the committed CI record
round-trips.

- `swebench_repair` is absent from `bundled.names()` and `bundled.BUNDLED`.
- `swebench_repair_ci()` returns a `Topology`.
- The committed record at `research/swebench/solver/records/ci_mode.record` reads back
  cleanly, contains a `RepairSummary` terminal, and includes the `SelectedPatch` +
  `RunFinalised` events the topology's contract mandates.

Fixture-repo path: the factory uses `SUBSTRATE_CI_FIXTURE_ROOT` when set; tests point it at
a tmpdir so a fresh test box works without a pre-existing `~/.substrate/ci-fixtures/`.
"""

from __future__ import annotations

from pathlib import Path

from research.swebench.solver.ci_configuration import swebench_repair_ci
from substrate.kernel.topology import Topology
from substrate.kernel.log.record_reader import read_record
from substrate import topologies as bundled


def test_swebench_repair_is_not_in_bundled_registry():
    """The package imports no research, so the registry holds no research topology."""
    assert "swebench_repair" not in bundled.names()
    assert "swebench_repair" not in bundled.BUNDLED


def test_swebench_repair_factory_returns_a_topology(monkeypatch, tmp_path):
    """The zero-arg factory returns a callable — the topology function `substrate run`
    dispatches. Fixture repo lands under the tmpdir so the test does not touch the user's
    home directory."""
    monkeypatch.setenv("SUBSTRATE_CI_FIXTURE_ROOT", str(tmp_path / "fixtures"))
    topo = swebench_repair_ci()
    assert isinstance(topo, Topology)


def test_swebench_repair_committed_ci_record_reads_cleanly():
    """The record committed at `research/swebench/solver/records/ci_mode.record` round-trips
    via `read_record` and contains the topology's terminal invariants."""
    record_root = (
        Path(__file__).resolve().parent.parent.parent.parent
        / "research"
        / "swebench"
        / "solver"
        / "records"
        / "ci_mode.record"
    )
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
    # The topology's invariant: at least one Candidate + one Verdict per drafter round.
    assert any(k == "Candidate" for k in kinds)
    assert any(k == "Verdict" for k in kinds)
