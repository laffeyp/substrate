# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on a live model that its code is checked in the inner run and only the artifact leaves."""

import pytest

from example_topologies.code_synthesis import Declaration, OuterArtifact
from example_topologies.code_synthesis.command_line import main
from substrate import read_record
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MODEL = "qwen2.5:7b-instruct"


@pytest.mark.realmodel
@pytest.mark.timeout(180)
def test_a_model_writes_two_functions_and_the_artifact_leaves(tmp_path):
    require_models(MODEL)

    main(["--model", MODEL, "--root", str(tmp_path / "run")])

    declarations = recorded(tmp_path / "run_inner", Declaration)
    (artifact,) = recorded(tmp_path / "run", OuterArtifact)
    (usage,) = recorded(tmp_path / "run_inner", ModelUsage)
    kinds = {event["kind"] for event in read_record(tmp_path / "run")}
    assert len(declarations) >= 2
    assert artifact.declarations == len(declarations)
    assert not kinds & {"CodeChunk", "Declaration", "DeclarationChecked"}
    assert usage.model == MODEL
