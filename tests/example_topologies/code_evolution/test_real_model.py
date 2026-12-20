# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that a live model writes a program that passes the gate and breeds the next ones."""

import pytest

from example_topologies.code_evolution import CodeEvolution, Evolved, Genome
from example_topologies.code_evolution.command_line import main
from example_topologies.code_evolution.selection import Selection
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate_language_models.model_call import ModelUsage
from example_topologies.coding_flow.task import CodingTask
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

pytestmark = pytest.mark.realmodel

_MODEL = "qwen2.5:7b-instruct"
_TASK = CodingTask(
    name="inc",
    spec=(
        "Write `def f(x: int) -> int`, which returns x + 1, in inc.py.\n"
        "Output only the file: a line `# path: inc.py`, then a fenced ```python block."
    ),
    gate="ruff check . && mypy --strict . && python -m pytest -c /dev/null -q",
    fixtures={
        "test_dev.py": "from inc import f\n\n\ndef test_inc() -> None:\n    assert f(1) == 2\n"
    },
    ci_good="",
    ci_bad="",
)


@pytest.mark.timeout(300)
async def test_a_program_of_the_model_passes_the_gate_and_breeds(tmp_path):
    require_models(_MODEL)
    evolution = CodeEvolution(
        _TASK,
        responders=[model_responder(_MODEL, temperature=0.8, max_tokens=4096)],
        prompts=prompt_environment("example_topologies.code_evolution"),
        selection=Selection(max_generations=2),
        candidates=2,
    )

    await evolution.run(tmp_path)

    second = [genome for genome in recorded(tmp_path, Genome) if genome.gen == 2]
    assert len(recorded(tmp_path, Evolved)) == 1
    assert second
    assert all(genome.parent_ids for genome in second)


@pytest.mark.timeout(300)
def test_the_command_asks_the_model_it_is_given(tmp_path):
    require_models(_MODEL)
    size = ["--generations", "1", "--candidates", "1"]

    exit_code = main(["--root", str(tmp_path), "--model", _MODEL, *size])

    assert exit_code == 0
    assert [usage.model for usage in recorded(tmp_path, ModelUsage)] == [_MODEL]


@pytest.mark.timeout(300)
def test_the_candidates_take_turns_between_the_models_it_is_given(tmp_path):
    models = [_MODEL, "llama3.2:1b"]
    require_models(*models)
    size = ["--generations", "1", "--candidates", "2"]

    main(["--root", str(tmp_path), "--model", *models, *size])

    assert {usage.model for usage in recorded(tmp_path, ModelUsage)} == set(models)
