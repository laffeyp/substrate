# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Each example runs through `substrate run --topology-module`, replays, and its record is current.

`examples/ci_configurations.py:<name>` builds the CI configuration of an example on access, so the
command line names an example by its module path, with no registry: each resolves, runs to a
record, and exits 0 with no network and no config.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

import substrate.examples.ci_configurations
from substrate.examples.ci_configurations import CI_CONFIGURATIONS, record_path
from substrate.testing_support.time_budget import run_as_recorded
from substrate.cli import main
from substrate.record.projections.divergence import first_divergence

_MODULE = Path(substrate.examples.ci_configurations.__file__).resolve()


@pytest.mark.timeout(30)
@pytest.mark.parametrize("name", sorted(CI_CONFIGURATIONS))
def test_run_example_via_cli(tmp_path, name):
    result = CliRunner().invoke(
        main, ["run", "--topology-module", f"{_MODULE}:{name}", "--root", str(tmp_path / name)]
    )
    assert result.exit_code == 0, f"{name}: {result.output}\n{result.exception!r}"
    assert (tmp_path / name).exists()


def test_unknown_example_errors_cleanly(tmp_path):
    result = CliRunner().invoke(
        main,
        ["run", "--topology-module", f"{_MODULE}:nonesuch", "--root", str(tmp_path / "x_nonesuch")],
    )
    assert result.exit_code == 64
    assert "no attribute 'nonesuch'" in result.output


def test_a_name_without_a_module_path_errors_cleanly(tmp_path):
    result = CliRunner().invoke(
        main, ["run", "--topology-module", "debate", "--root", str(tmp_path / "x_debate")]
    )
    assert result.exit_code == 64
    assert "path/to/module.py:attribute" in result.output


@pytest.mark.parametrize("name", sorted(CI_CONFIGURATIONS))
def test_tail_a_committed_record(name):
    result = CliRunner().invoke(main, ["tail", str(record_path(name))])
    assert result.exit_code == 0, result.output
    assert "RunStarted" in result.output and "RunFinalised" in result.output


def test_the_pair_coding_record_is_named_pair_coding():
    assert "pair_coding" in CI_CONFIGURATIONS
    assert record_path("pair_coding").exists()


@pytest.mark.timeout(60)
@pytest.mark.parametrize("name", sorted(CI_CONFIGURATIONS))
async def test_committed_record_is_current(tmp_path, name):
    fresh = await run_as_recorded(tmp_path / name, CI_CONFIGURATIONS[name])
    rs = next(e for e in fresh if e["kind"] == "substrate.RunStarted")
    nondet = [
        pk["kind"] for pk in rs["payload"]["topology"]["producer_kinds"] if not pk["deterministic"]
    ]
    if nondet:
        pytest.skip(
            f"{name}: non-deterministic producers {nondet} — not byte-reproducible, currency gate N/A"
        )
    div = first_divergence(record_path(name), fresh)
    assert div is None, (
        f"{name}: committed record is STALE — a fresh run diverges from it. "
        f"Regenerate via `uv run python scripts/gen_topology_records.py` ({div})"
    )
