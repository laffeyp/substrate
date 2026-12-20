---
id: 227
status: pending
phase: 4
pass_kind: observation
---

# Sprint 227 — the ensemble is run by its command, and by a live model

## scope

Two tests of the whole example are created. `test_command_line.py` runs `main()` with the stand-ins. `test_real_model.py` runs the ensemble on live Ollama models and takes the place of `test_ensemble_real_disagreement_and_cancel`.

## prerequisites

- 016 (creates `require_models`)
- 101 (creates `recorded`)
- 226 (creates `examples/ensemble/command_line.py`)

## context_files

- `../standards/python-form.md`
- `../sdd-kit-3/AGENTS.md`
- `examples/ensemble/command_line.py`, as card 226 creates it
- `examples/responders.py`, as card 010 creates it
- `tests/support/ollama_models.py`, as card 016 creates it
- `tests/examples/test_real_model_demos.py`, lines 49–83

## signal contract

### Emits

- no tag of the vocabulary; the events are those of `Ensemble`

### Consumes

- the files under `context_files`

### Invariants

- `tests/examples/test_real_model_demos.py` does not change; the closing group removes it.

## artifact contract

### Files created

- `tests/examples/ensemble/test_command_line.py`
- `tests/examples/ensemble/test_real_model.py`

### Files modified

- none

### Edits

**`tests/examples/ensemble/test_command_line.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests that the command of the ensemble runs what its flags say."""

import pytest

from examples.ensemble import Candidate, Verdict
from examples.ensemble.command_line import main
from substrate.event.lifecycle import ProducerCancelled
from tests.support.recorded_events import recorded


def test_the_command_records_five_answers_and_a_verdict(tmp_path):
    assert main(["--root", str(tmp_path)]) == 0

    assert len(recorded(tmp_path, Candidate)) == 5
    assert len(recorded(tmp_path, Verdict)) == 1


def test_two_members_that_linger_are_cancelled(tmp_path):
    main(["--linger", "5", "--root", str(tmp_path)])

    assert len(recorded(tmp_path, Candidate)) == 3
    assert len(recorded(tmp_path, ProducerCancelled)) == 2


def test_a_quorum_of_more_than_the_members_is_a_usage_error(tmp_path, capsys):
    with pytest.raises(SystemExit):
        main(["--quorum", "9", "--root", str(tmp_path)])

    assert "quorum must be <= 5 members, got 9" in capsys.readouterr().err
```

**`tests/examples/ensemble/test_real_model.py`**, the whole new file:

```python
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
# Copyright (C) 2026 Peter Laffey
"""Tests on live models that members disagree, one answer is picked and the slow are cancelled."""

import pytest

from examples.ensemble import Candidate, Ensemble, Verdict
from examples.ensemble.command_line import main
from examples.prompts import prompt_environment
from examples.responders import model_responder
from substrate.event.lifecycle import ProducerCancelled
from substrate.models.model_call import ModelUsage
from tests.support.ollama_models import require_models
from tests.support.recorded_events import recorded

MEMBER_MODEL = "llama3.2:1b"
ADJUDICATOR_MODEL = "qwen2.5:7b-instruct"
SEEDS = {"m0": 0, "m1": 1, "m2": 4, "slowA": 6, "slowB": 9}


@pytest.mark.realmodel
@pytest.mark.timeout(120)
async def test_members_disagree_and_an_adjudicator_picks_one(tmp_path):
    require_models(MEMBER_MODEL, ADJUDICATOR_MODEL)
    prompts = prompt_environment("examples.ensemble")
    system = prompts.get_template("member_system.j2").render()
    ensemble = Ensemble(
        "In one word, what is the most important quality in a leader?",
        members={
            name: model_responder(
                MEMBER_MODEL, system=system, temperature=0.9, max_tokens=64, seed=seed
            )
            for name, seed in SEEDS.items()
        },
        adjudicator=model_responder(ADJUDICATOR_MODEL, max_tokens=64, seed=0),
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
```

### Content assertions

- `grep -q "pytest.mark.realmodel" tests/examples/ensemble/test_real_model.py`
- `sh -c 'test "$(grep -c "^def test_" tests/examples/ensemble/test_command_line.py)" -eq 3'`

### Command exit codes

- `uv run --locked --extra dev --python 3.12 ruff check tests/examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 ruff format --check tests/examples/ensemble` returns 0
- `uv run --locked --extra dev --python 3.12 pytest tests/examples/ensemble` returns 0

## observation contract

### Input fixtures

- `main()` with no flag but `--root`, and with `--linger 5`.
- The question about a leader, put to `llama3.2:1b` five times with five seeds, and `qwen2.5:7b-instruct` as the adjudicator.

### Expected runtime signals

- Five `Candidate` and one `Verdict`; with `--linger 5` three `Candidate` and two `substrate.ProducerCancelled`.
- With `--quorum 9` a usage error, and no run.
- From the live models at least two different answers, one `Verdict` and two cancelled members.
- From `main()` with `--model llama3.2:1b` a `ModelUsage` for each answer, all of that model.

## rules

- 10: both files are named for what they test.
- 12: `require_models` skips where the models are absent.
- 21: the claim is read from the record.

## done criteria

The five tests pass; on a machine without the models the last two are skipped with their reason.

## notes

The question and the five seeds are those of the old live test, which chose them because the members then disagree. The old test also gave the adjudicator a system prompt; card 222 says why it is gone.

## self-review checklist

- [x] Scope is bounded and names one property.
- [x] `context_files` covers what the builder reads.
- [x] `Emits` names no tag outside the vocabulary.
- [x] Every assertion and command is runnable and passes on exit 0.
- [x] The observation contract is present.
- [x] Two files, one concept.
