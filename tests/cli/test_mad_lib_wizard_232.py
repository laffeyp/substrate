# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Sprint 232 — Mad Lib wizard: the CLI --wizard.

Wizard CLI tested end-to-end with piped answers; loaded-back-through-bundles.load_bundle asserts
the render produces a valid bundle.
"""

from __future__ import annotations

from pathlib import Path

import pytest
from click.testing import CliRunner

from substrate.cli._common import EXIT_CONFIG


@pytest.fixture
def wizard_env(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    """Point _BUNDLES_ROOT at tmp so the CLI writes into isolation."""

    monkeypatch.setattr("substrate.cli.bundle._bundles_root_cli", lambda: tmp_path)
    return tmp_path


def test_wizard_writes_valid_bundle_that_loads_back(wizard_env: Path) -> None:
    from substrate import cli
    from substrate.session.bundles import load_bundle

    runner = CliRunner()
    # Feed answers per default.tmpl.md's slot list, in declared order:
    # role, methodology, style, per_turn_prefix, security_flag.
    piped = "\n".join(
        [
            "reviewer",  # role
            "review the diff carefully",  # methodology
            "blunt",  # style
            "",  # per_turn_prefix (empty)
            "y",  # security_flag
        ]
    )
    result = runner.invoke(cli.main, ["bundle", "create", "wizard-test", "--wizard"], input=piped)
    assert result.exit_code == 0, result.output
    bundle = load_bundle("wizard-test", bundles_root=wizard_env)
    assert bundle.name == "wizard-test"
    assert bundle.methodology == "review the diff carefully"
    assert bundle.style == "blunt"
    assert "unsafe pattern" in bundle.per_turn.lower()


def test_wizard_bare_no_flag_still_scaffolds_empty(wizard_env: Path) -> None:
    """Regression: `substrate bundle create <name>` without --wizard
    keeps its sprint 222 shape (empty slots + bundle.toml + corpus/)."""
    from substrate import cli
    from substrate.session.bundles import load_bundle

    result = CliRunner().invoke(cli.main, ["bundle", "create", "empty-bundle"])
    assert result.exit_code == 0, result.output
    bundle = load_bundle("empty-bundle", bundles_root=wizard_env)
    assert bundle.methodology == ""
    assert bundle.style == ""
    assert bundle.per_turn == ""


def test_wizard_unknown_template_exits_config(wizard_env: Path) -> None:
    from substrate import cli

    result = CliRunner().invoke(cli.main, ["bundle", "create", "x", "--wizard=no-such-template"])
    assert result.exit_code == EXIT_CONFIG
    assert "template" in result.output.lower()
