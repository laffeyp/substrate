# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that each document is read, the gaps are named and an answer is given."""

import pytest

from example_topologies.research_sweep import Finding, Gaps, Synthesis
from example_topologies.research_sweep.command_line import main
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(300)
def test_a_model_reads_criticizes_and_answers(tmp_path):
    require_models(MODEL)

    main(["--model", MODEL, "--root", str(tmp_path / "run")])

    findings = [finding.note for finding in recorded(tmp_path / "run", Finding)]
    (gaps,) = recorded(tmp_path / "run", Gaps)
    (synthesis,) = recorded(tmp_path / "run", Synthesis)
    assert len(findings) == 3
    assert not any("failed:" in text for text in (*findings, gaps.note, synthesis.text))
    assert {usage.model for usage in recorded(tmp_path / "run", ModelUsage)} == {MODEL}
