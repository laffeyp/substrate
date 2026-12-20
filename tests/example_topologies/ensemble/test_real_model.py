# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on live models that members disagree, one answer is picked and the slow are cancelled."""

import pytest

from example_topologies.ensemble import Candidate, Ensemble, Verdict
from example_topologies.ensemble.command_line import main
from example_topologies.prompts import prompt_environment
from example_topologies.responders import model_responder
from substrate.event.lifecycle import ProducerCancelled
from substrate_language_models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from example_topologies.recorded_events import recorded

MEMBER_MODEL = "llama3.2:1b"
ADJUDICATOR_MODEL = "qwen2.5:7b-instruct"
SEEDS = {"m0": 0, "m1": 1, "m2": 4, "slowA": 6, "slowB": 9}


@pytest.mark.realmodel
@pytest.mark.timeout(120)
async def test_members_disagree_and_an_adjudicator_picks_one(tmp_path):
    require_models(MEMBER_MODEL, ADJUDICATOR_MODEL)
    prompts = prompt_environment("example_topologies.ensemble")
    system = prompts.get_template("member_system.j2").render()
    ensemble = Ensemble(
        "In one word, what is the most important quality in a leader?",
        members={
            name: model_responder(
                MEMBER_MODEL, system=system, temperature=0.9, max_tokens=64, seed=seed
            )
            for name, seed in SEEDS.items()
        },
        adjudicator=model_responder(
            ADJUDICATOR_MODEL,
            system=prompts.get_template("adjudicator_system.j2").render(),
            max_tokens=64,
            seed=0,
        ),
        prompts=prompts,
        slow_members=frozenset({"slowA", "slowB"}),
        linger_seconds=8.0,
    )

    await ensemble.run(tmp_path / "run")

    candidates = recorded(tmp_path / "run", Candidate)
    (verdict,) = recorded(tmp_path / "run", Verdict)
    assert len({candidate.answer.strip().lower() for candidate in candidates}) >= 2
    assert verdict.chosen in SEEDS
    assert len(recorded(tmp_path / "run", ProducerCancelled)) == 2


@pytest.mark.realmodel
@pytest.mark.timeout(120)
def test_the_model_the_command_names_gives_every_answer(tmp_path):
    require_models(MEMBER_MODEL)

    main(["--model", MEMBER_MODEL, "--root", str(tmp_path / "run")])

    models = [usage.model for usage in recorded(tmp_path / "run", ModelUsage)]
    assert len(recorded(tmp_path / "run", Verdict)) == 1
    assert len(models) >= 4
    assert set(models) == {MEMBER_MODEL}


@pytest.mark.realmodel
@pytest.mark.timeout(120)
def test_a_stronger_model_may_pick_among_the_answers_of_a_small_one(tmp_path):
    require_models(MEMBER_MODEL, ADJUDICATOR_MODEL)
    models = ["--model", MEMBER_MODEL, "--adjudicator-model", ADJUDICATOR_MODEL]

    main([*models, "--root", str(tmp_path / "run")])

    used = [usage.model for usage in recorded(tmp_path / "run", ModelUsage)]
    assert used.count(ADJUDICATOR_MODEL) == 1
    assert set(used) == {MEMBER_MODEL, ADJUDICATOR_MODEL}
